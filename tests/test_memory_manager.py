# ZYRON/tests/test_memory_manager.py
import unittest
import os
import sqlite3
from unittest.mock import MagicMock
from memory.sqlite_store import SQLiteStore
from memory.vector_store import VectorStore
from memory.memory_manager import MemoryManager

class TestMemoryManager(unittest.TestCase):
    def setUp(self):
        # Create a temp SQLite db
        self.db_path = "temp_test.db"
        self.sqlite = SQLiteStore(self.db_path)
        
        # Mock ChromaDB vector store
        self.vector = MagicMock()
        self.manager = MemoryManager(self.sqlite, self.vector)

    def tearDown(self):
        self.sqlite.close()
        if os.path.exists(self.db_path):
            try:
                os.remove(self.db_path)
            except Exception:
                pass

    def test_memory_survives_app_restart(self):
        """relational data must persist after database connections close and re-open."""
        self.sqlite.save_message("session_1", "user", "Hello Zyron")
        
        # Close connection
        self.sqlite.close()
        
        # Reconnect
        reconnected_db = SQLiteStore(self.db_path)
        messages = reconnected_db.load_messages("session_1")
        self.assertEqual(len(messages), 1)
        self.assertEqual(messages[0]["content"], "Hello Zyron")
        reconnected_db.close()

    def test_semantic_retrieval_returns_relevant_results(self):
        """MemoryManager must query local vector databases and return parsed strings."""
        # Setup mock vector response mapping
        self.vector.search_memories.return_value = [
            {"id": "doc1", "text": "Python is dynamic", "distance": 0.2, "metadata": {"timestamp": 1718000000}},
            {"id": "doc2", "text": "Playwright runs headful", "distance": 0.8, "metadata": {"timestamp": 1718100000}}
        ]
        
        results = self.manager.retrieve_weighted_context("python coding", limit=2)
        
        self.assertEqual(len(results), 2)
        # Weighting checks: first item should be "Python is dynamic" because distance is smaller
        self.assertEqual(results[0], "Python is dynamic")
        self.vector.search_memories.assert_called_with("conversations", "python coding", limit=4)

if __name__ == "__main__":
    unittest.main()
