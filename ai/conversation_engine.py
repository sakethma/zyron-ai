# ZYRON/ai/conversation_engine.py
import asyncio
import time
import requests
from typing import AsyncIterator, List, Dict, Any, Optional
from .model_manager import ModelManager
from .tool_registry import ToolRegistry
from .confirmation_gate import ConfirmationGate

class ResponseChunk:
    def __init__(self, content: str, is_tool: bool = False, is_error: bool = False):
        self.content = content
        self.is_tool = is_tool
        self.is_error = is_error

class ConversationEngine:
    """
    Main cognitive engine orchestrating prompt assemblies, context sizing,
    tool execution loops, and database logging.
    """
    def __init__(self, model_manager: ModelManager, tool_registry: ToolRegistry, 
                 confirmation_gate: ConfirmationGate, sqlite_store=None, vector_store=None):
        self.model_manager = model_manager
        self.tool_registry = tool_registry
        self.confirmation_gate = confirmation_gate
        self.sqlite = sqlite_store
        self.vector = vector_store
        self.system_prompt = (
            "You are ZYRON, a fully offline Windows AI desktop assistant. "
            "You have direct system control through tools. Be brief and professional."
        )

    async def process_turn(self, user_input: str, conversation_id: str) -> AsyncIterator[ResponseChunk]:
        """
        Processes a conversation turn.
        Retrieves memory, compiles prompt context, handles tool calls,
        manages gates, and streams text chunks back to UI.
        """
        # 1. Retrieve long-term memory from ChromaDB (Semantic Search)
        retrieved_memory = ""
        if self.vector:
            try:
                memories = self.vector.search_memories("conversations", user_input, limit=2)
                if memories:
                    # memories returned by search_memories are dicts, extract 'text'
                    retrieved_memory = "\n".join([m.get("text", "") for m in memories if isinstance(m, dict)])
            except Exception as e:
                print(f"[ConversationEngine] Vector retrieve error: {e}")

        # 2. Load and manage SQLite history with sliding-window truncation
        history = []
        if self.sqlite:
            history = self.sqlite.load_messages(conversation_id)
            # Perform summarization if context is nearing limit
            history = await self._manage_context_window(history)

        # Assemble prompt payload
        messages = [{"role": "system", "content": self.system_prompt}]
        if retrieved_memory:
            messages.append({
                "role": "system",
                "content": f"Relevant long-term memories/facts:\n{retrieved_memory}"
            })
            
        for msg in history:
            messages.append({"role": msg["role"], "content": msg["content"]})
        
        # Add new user query
        messages.append({"role": "user", "content": user_input})

        # Save user query to sqlite history
        if self.sqlite:
            self.sqlite.save_message(conversation_id, "user", user_input, self.model_manager.active_model)

        # 3. Model interaction loop (supporting tool calls)
        active_model = self.model_manager.active_model
        model_meta = self.model_manager.SUPPORTED_MODELS.get(active_model, {"tool_calling": False})
        
        native_tools = self.tool_registry.get_tool_schemas() if model_meta["tool_calling"] else None
        if not model_meta["tool_calling"]:
            # Append prompt instructions for model to output XML tags
            messages[0]["content"] += self.tool_registry.generate_fallback_system_instructions()

        async for chunk in self._generate_from_messages(
            messages, conversation_id, active_model, model_meta, native_tools, user_input
        ):
            yield chunk

    async def _generate_from_messages(
        self, messages, conversation_id, active_model, model_meta, native_tools, save_user_input=""
    ):
        """
        Core generation loop. Separated from process_turn so tool follow-ups
        can continue without saving empty user messages to SQLite.
        """
        retry_count = 0
        max_retries = 3
        backoff = 1.0

        while retry_count < max_retries:
            try:
                response = self.model_manager.client.chat(
                    model=active_model,
                    messages=messages,
                    tools=native_tools,
                    stream=True
                )

                full_reply_text = ""
                tool_calls_requested = []

                # Stream response chunks to the UI
                for chunk in response:
                    message_chunk = chunk.get("message", {})
                    if "tool_calls" in message_chunk:
                        tool_calls_requested.extend(message_chunk["tool_calls"])
                    content_chunk = message_chunk.get("content", "")
                    if content_chunk:
                        full_reply_text += content_chunk
                        yield ResponseChunk(content_chunk)

                # Handle fallback tool parsing for models without native tool support
                if not model_meta["tool_calling"] and not tool_calls_requested:
                    name, args, err = self.tool_registry.parse_fallback_tool_call(full_reply_text)
                    if name:
                        tool_calls_requested.append({"function": {"name": name, "arguments": args}})
                    elif err:
                        print(f"[ConversationEngine] Fallback parse failed: {err}. Injecting correction.")
                        messages.append({"role": "assistant", "content": full_reply_text})
                        messages.append({"role": "system", "content": f"[SYSTEM WARNING] {err} Please correct the format."})
                        async for c in self._generate_from_messages(
                            messages, conversation_id, active_model, model_meta, native_tools
                        ):
                            yield c
                        return

                # Execute any tool calls
                if tool_calls_requested:
                    for tool_call in tool_calls_requested:
                        func_info = tool_call["function"]
                        name = func_info["name"]
                        args = func_info["arguments"]
                        risk = self.tool_registry.get_risk_level(name)

                        yield ResponseChunk(f"\n[Requesting tool: {name}]...\n", is_tool=True)
                        approved = self.confirmation_gate.evaluate_and_gate(name, args, risk)

                        if approved:
                            yield ResponseChunk(f"[Running: {name}]...\n", is_tool=True)
                            success, result = self.tool_registry.execute_tool(name, args)
                            result_str = str(result)
                            yield ResponseChunk(f"[Result]: {result_str}\n", is_tool=True)
                        else:
                            result_str = "Action cancelled by security gate."
                            yield ResponseChunk("[Execution Denied by User]\n", is_tool=True)

                        # Log the tool action
                        if self.sqlite:
                            cursor = self.sqlite.conn.cursor()
                            cursor.execute(
                                "INSERT OR IGNORE INTO tool_logs (id, tool_name, arguments, risk_level, approved) "
                                "VALUES (?, ?, ?, ?, ?)",
                                (time.strftime("%Y%m%d%H%M%S%f"), name, str(args), risk, 1 if approved else 0)
                            )
                            self.sqlite.conn.commit()

                        # Append tool result and recurse WITHOUT saving empty user message
                        messages.append({"role": "assistant", "content": full_reply_text})
                        messages.append({"role": "tool", "content": result_str, "name": name})
                        async for next_chunk in self._generate_from_messages(
                            messages, conversation_id, active_model, model_meta, native_tools
                        ):
                            yield next_chunk
                        return

                # Persist assistant reply to SQLite + vector memory
                if self.sqlite and full_reply_text:
                    self.sqlite.save_message(conversation_id, "assistant", full_reply_text, active_model)
                    if self.vector and save_user_input:
                        doc_id = f"msg_{conversation_id}_{int(time.time())}"
                        try:
                            self.vector.add_memory("conversations", save_user_input, {"type": "user"}, doc_id + "_u")
                            self.vector.add_memory("conversations", full_reply_text, {"type": "assistant"}, doc_id + "_a")
                        except Exception as ve:
                            print(f"[ConversationEngine] Vector store write error: {ve}")

                break  # Turn completed successfully

            except (requests.exceptions.RequestException, Exception) as err:
                print(f"[ConversationEngine] Ollama error: {err}. Retry {retry_count+1}/{max_retries}...")
                retry_count += 1
                if retry_count >= max_retries:
                    # Yield error as a SEPARATE error chunk — callers route this to a new bubble
                    yield ResponseChunk(
                        "\u26a0 Cannot reach Ollama. Make sure it is running: `ollama serve`",
                        is_error=True
                    )
                    return
                await asyncio.sleep(backoff)
                backoff *= 2.0

    async def _manage_context_window(self, history: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Handles sliding-window memory compression.
        If history contains > 12 messages, summarizes the oldest ones (except system/last 3)
        to maintain a small sliding context window.
        """
        if len(history) <= 12:
            return history

        print("[ConversationEngine] Context window limit reached. Summarizing old turns...")
        
        # Keep last 3 turns (6 messages) and the system prompt intact
        keep_turns = history[-6:]
        summarize_turns = history[:-6]
        
        # Build text string to summarize
        summary_payload = "\n".join([f"{m['role'].upper()}: {m['content']}" for m in summarize_turns])
        
        summary_prompt = (
            f"Summarize the following conversation history between the user and ZYRON "
            f"into a compact bulleted list of facts/preferences:\n\n{summary_payload}"
        )
        
        active_model = self.model_manager.active_model
        try:
            # Quick summary call
            res = self.model_manager.client.generate(model=active_model, prompt=summary_prompt)
            summary_txt = res.get("response", "Conversation summary failed.")
            
            # Combine summarized memory block with the remaining recent turns
            compressed_history = [
                {"role": "system", "content": f"Summary of older turns:\n{summary_txt}"}
            ]
            compressed_history.extend(keep_turns)
            return compressed_history
        except Exception as e:
            print(f"[ConversationEngine] Context summarization error: {e}")
            return history[-8:] # Naive fallback: keep last 8 entries
