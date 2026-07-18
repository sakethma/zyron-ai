# ZYRON/memory/sqlite_store.py
import sqlite3
import os
from typing import List, Dict, Any, Optional

class SQLiteStore:
    """
    Manages the relational database layer.
    Enables WAL mode to allow concurrent read/write access from the main UI
    thread and background processing workers without lock contention.
    """
    def __init__(self, db_path: str = "database/zyron.db"):
        self.db_path = db_path
        dirname = os.path.dirname(self.db_path)
        if dirname:
            os.makedirs(dirname, exist_ok=True)
        self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self._init_db()

    def _init_db(self):
        """Initializes tables and turns on WAL mode."""
        # Enable Write-Ahead Logging
        self.conn.execute("PRAGMA journal_mode=WAL;")
        self.conn.execute("PRAGMA foreign_keys = ON;")
        
        schema_path = "database/schema.sql"
        if os.path.exists(schema_path):
            with open(schema_path, "r") as f:
                self.conn.executescript(f.read())
            self.conn.commit()

    def get_setting(self, key: str) -> Optional[str]:
        cursor = self.conn.cursor()
        cursor.execute("SELECT value FROM settings WHERE key = ?", (key,))
        row = cursor.fetchone()
        return row["value"] if row else None

    def set_setting(self, key: str, value: str):
        cursor = self.conn.cursor()
        cursor.execute(
            "INSERT OR REPLACE INTO settings (key, value, updated_at) VALUES (?, ?, CURRENT_TIMESTAMP)",
            (key, value)
        )
        self.conn.commit()

    def save_message(self, conversation_id: str, role: str, content: str, model_used: Optional[str] = None):
        cursor = self.conn.cursor()
        # Auto-create conversation if it doesn't exist to satisfy FK constraints
        cursor.execute(
            "INSERT OR IGNORE INTO conversations (id, title) VALUES (?, ?)",
            (conversation_id, f"Conversation {conversation_id[:8]}")
        )
        message_id = os.urandom(8).hex()
        cursor.execute(
            "INSERT INTO messages (id, conversation_id, role, content, model_used) VALUES (?, ?, ?, ?, ?)",
            (message_id, conversation_id, role, content, model_used)
        )
        self.conn.commit()

    def load_messages(self, conversation_id: str) -> List[Dict[str, Any]]:
        cursor = self.conn.cursor()
        # Auto-create conversation if it doesn't exist to satisfy FK constraints
        cursor.execute(
            "INSERT OR IGNORE INTO conversations (id, title) VALUES (?, ?)",
            (conversation_id, f"Conversation {conversation_id[:8]}")
        )
        self.conn.commit()
        cursor.execute("SELECT * FROM messages WHERE conversation_id = ? ORDER BY timestamp ASC", (conversation_id,))
        return [dict(row) for row in cursor.fetchall()]

    def close(self):
        self.conn.close()
