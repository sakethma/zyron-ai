# ZYRON/ui/controllers/chat_controller.py
from PySide6.QtCore import QObject, Signal, Slot, Property


class ChatController(QObject):
    """
    Handles communication streams and model swappers for the Chat panel.
    Exposes conversational logs list to QML.
    """
    messageReceived = Signal(str, str) # Emits (role, content)
    generationProgress = Signal(str)    # Emits chunks for real-time text streaming
    modelsListChanged = Signal()

    def __init__(self, conversation_engine=None, parent=None):
        super().__init__(parent)
        self.engine = conversation_engine
        self._models = ["gemma3:4b", "qwen2.5:3b", "llama3.2:3b", "phi3:mini"]
        self._current_model = "gemma3:4b"

    @Property(str, notify=modelsListChanged)
    def currentModel(self) -> str:
        return self._current_model

    @currentModel.setter
    def currentModel(self, model: str):
        if self._current_model != model:
            self._current_model = model
            self.modelsListChanged.emit()

    @Property(list, notify=modelsListChanged)
    def availableModels(self) -> list:
        return self._models

    @Slot(str)
    def sendMessage(self, user_query: str):
        """
        Sends user message into conversation queue.
        Triggers async model query in a background thread to keep UI thread responsive.
        """
        import threading
        print(f"[ChatController] Sending query: {user_query}")
        self.messageReceived.emit("user", user_query)
        
        thread = threading.Thread(target=self._run_generation, args=(user_query,), daemon=True)
        thread.start()

    def _run_generation(self, user_query: str):
        import asyncio
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            loop.run_until_complete(self._async_generate(user_query))
        finally:
            loop.close()

    async def _async_generate(self, user_query: str):
        try:
            if not self.engine:
                self.messageReceived.emit("assistant", "Error: ConversationEngine not initialized.")
                return

            # Ensure model manager active model matches our selection
            self.engine.model_manager.active_model = self._current_model

            has_streamed = False
            # Stream response turn — each chunk updates the live bubble in the UI
            async for chunk in self.engine.process_turn(user_query, "default_conversation"):
                if chunk.content:
                    if getattr(chunk, "is_error", False):
                        # Emit error as a clean standalone bubble, not appended to streaming text
                        self.messageReceived.emit("assistant", chunk.content)
                    else:
                        self.generationProgress.emit(chunk.content)
                        has_streamed = True

            # NOTE: Do NOT emit messageReceived here for the assistant reply.
            # Chat.qml builds the assistant bubble incrementally via generationProgress.
            # Emitting again would create a duplicate second bubble with the full text.
            if not has_streamed:
                # Fallback if engine returned nothing (e.g. Ollama offline)
                self.messageReceived.emit("assistant", "[No response. Check that Ollama is running locally.]")

        except Exception as e:
            print(f"[ChatController] Error in generation thread: {e}")
            # Emit error as a clean standalone bubble, not appended to streaming text
            self.messageReceived.emit("assistant", f"[Error: {e}]")

    @Slot(str)
    def selectModel(self, model_name: str):
        print(f"[ChatController] Swapping to model: {model_name}")
        self.currentModel = model_name
