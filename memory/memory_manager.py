# ZYRON/memory/memory_manager.py
import time
import math
from .sqlite_store import SQLiteStore
from .vector_store import VectorStore
from typing import List, Dict, Any

class MemoryManager:
    """
    Unified manager orchestrating short-term history and long-term semantic searches.
    Blends similarity and recency weights to prioritize matching contexts.
    """
    def __init__(self, sqlite_store: SQLiteStore, vector_store: VectorStore):
        self.sql = sqlite_store
        self.vector = vector_store

    def record_interaction(self, conversation_id: str, user_text: str, assistant_text: str):
        """
        Pushes data to SQLite and adds vectors to ChromaDB.
        """
        # Save to SQLite
        self.sql.save_message(conversation_id, "user", user_text)
        self.sql.save_message(conversation_id, "assistant", assistant_text)
        
        # Save user text to conversations collections
        timestamp = time.time()
        doc_id = f"exchange_{conversation_id}_{int(timestamp)}"
        metadata = {
            "conversation_id": conversation_id,
            "timestamp": timestamp,
            "role": "user"
        }
        self.vector.add_memory("conversations", user_text, metadata, doc_id)

    def retrieve_weighted_context(self, query: str, limit: int = 3, w_relevance: float = 0.7, w_recency: float = 0.3) -> List[str]:
        """
        Searches ChromaDB vector collection and weights results based on
        semantic distance relevance AND time age recency.
        """
        matches = self.vector.search_memories("conversations", query, limit=limit * 2)
        if not matches:
            return []

        weighted_results = []
        current_time = time.time()

        for match in matches:
            distance = match.get("distance", 1.0)
            
            # 1. Normalize similarity score (distance ranges from 0 to 2 usually)
            relevance_score = max(0.0, 1.0 - (distance / 2.0))
            
            # 2. Extract timestamp and calculate age-based decay
            metadata = match.get("metadata", {})
            entry_time = metadata.get("timestamp", current_time)
            
            age_seconds = max(0.0, current_time - entry_time)
            age_days = age_seconds / 86400.0
            
            # Exponential decay factor (alpha = 0.1 means 10-day half-life roughly)
            recency_score = math.exp(-0.1 * age_days)

            # 3. Calculate weighted average
            combined_score = (w_relevance * relevance_score) + (w_recency * recency_score)
            weighted_results.append((combined_score, match["text"]))

        # Sort by combined score descending
        weighted_results.sort(key=lambda x: x[0], reverse=True)
        
        # Return top-k document strings
        return [item[1] for item in weighted_results[:limit]]
