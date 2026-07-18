-- ZYRON SQLite Database Schema
-- Location: ZYRON/database/schema.sql

PRAGMA foreign_keys = ON;

-- 1. CONVERSATIONS & CHAT HISTORY
CREATE TABLE IF NOT EXISTS conversations (
    id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS messages (
    id TEXT PRIMARY KEY,
    conversation_id TEXT NOT NULL,
    role TEXT CHECK(role IN ('system', 'user', 'assistant', 'tool')) NOT NULL,
    content TEXT NOT NULL,
    model_used TEXT,
    tokens_used INTEGER,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (conversation_id) REFERENCES conversations(id) ON DELETE CASCADE
);

-- Indices for faster message retrieval
CREATE INDEX IF NOT EXISTS idx_messages_conversation ON messages(conversation_id);
CREATE INDEX IF NOT EXISTS idx_messages_timestamp ON messages(timestamp);

-- 2. PRODUCTIVITY: TASKS & NOTES
CREATE TABLE IF NOT EXISTS tasks (
    id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    description TEXT,
    status TEXT CHECK(status IN ('pending', 'in_progress', 'completed', 'failed')) DEFAULT 'pending',
    priority TEXT CHECK(priority IN ('low', 'medium', 'high')) DEFAULT 'medium',
    due_date TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS notes (
    id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    content TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 3. SYSTEM PREFERENCES & SETTINGS
CREATE TABLE IF NOT EXISTS settings (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    category TEXT CHECK(category IN ('general', 'ai', 'voice', 'vision', 'automation')) DEFAULT 'general',
    description TEXT,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Insert default settings if they don't exist
INSERT OR IGNORE INTO settings (key, value, category, description) VALUES
('ollama_url', 'http://localhost:11434', 'ai', 'Local Ollama API service endpoint'),
('active_model', 'gemma3:4b', 'ai', 'Active LLM model identifier'),
('stt_model_path', 'models/whisper-tiny-en', 'voice', 'Path to faster-whisper CTranslate2 model'),
('tts_voice_path', 'models/piper-voices/en_US-lessac-medium.onnx', 'voice', 'Path to Piper TTS ONNX voice file'),
('wake_word_sensitivity', '0.5', 'voice', 'openWakeWord sensitivity threshold'),
('system_volume', '80', 'voice', 'Default speech output volume percent'),
('vision_face_rec_enabled', 'false', 'vision', 'Enable face recognition-based auto-unlock'),
('theme_style', 'cyberpunk', 'general', 'UI color palette theme setting');

-- 4. SAFETY GATE & TOOL EXECUTION AUDIT LOGS
CREATE TABLE IF NOT EXISTS tool_logs (
    id TEXT PRIMARY KEY,
    tool_name TEXT NOT NULL,
    arguments TEXT NOT NULL,
    risk_level TEXT CHECK(risk_level IN ('LOW', 'HIGH')) NOT NULL,
    approved INTEGER CHECK(approved IN (0, 1)) NOT NULL,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Trigger to auto-update the updated_at fields
CREATE TRIGGER IF NOT EXISTS update_conversations_timestamp 
AFTER UPDATE ON conversations
BEGIN
    UPDATE conversations SET updated_at = CURRENT_TIMESTAMP WHERE id = old.id;
END;

CREATE TRIGGER IF NOT EXISTS update_tasks_timestamp 
AFTER UPDATE ON tasks
BEGIN
    UPDATE tasks SET updated_at = CURRENT_TIMESTAMP WHERE id = old.id;
END;

CREATE TRIGGER IF NOT EXISTS update_notes_timestamp 
AFTER UPDATE ON notes
BEGIN
    UPDATE notes SET updated_at = CURRENT_TIMESTAMP WHERE id = old.id;
END;
