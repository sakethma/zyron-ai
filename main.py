# ZYRON/main.py
import sys
import os
from PySide6.QtGui import QGuiApplication
from PySide6.QtQml import QQmlApplicationEngine

# Imports from core layers
from memory.sqlite_store import SQLiteStore
from memory.vector_store import VectorStore
from memory.memory_manager import MemoryManager
from ai.model_manager import ModelManager
from ai.tool_registry import ToolRegistry
from ai.confirmation_gate import ConfirmationGate
from ai.conversation_engine import ConversationEngine
from automation.system_control import set_confirmation_gate

# Imports from audio layers
from voice.audio_device_manager import AudioDeviceManager
from voice.stt_engine import STTEngine
from voice.tts_engine import TTSEngine

# Imports from controllers
from ui.controllers.main_controller import MainController
from ui.controllers.chat_controller import ChatController
from ui.controllers.voice_controller import VoiceController
from ui.controllers.system_controller import SystemController
from utils.installer_check import EnvironmentVerifier

def main():
    # 1. Run Pre-flight Environment Verification
    verifier = EnvironmentVerifier()
    check_results = verifier.run_all_checks()
    
    for key, val in check_results.items():
        if not val["passed"]:
            print(f"[WARNING] Dependency missing: {key}. Instruction: {val['instruction']}")

    # 2. Boot PySide6 QML GUI Application Context
    app = QGuiApplication(sys.argv)
    engine = QQmlApplicationEngine()

    # 3. Initialize Core Databases and Orchestrators
    sqlite_store = SQLiteStore("database/zyron.db")
    vector_store = VectorStore("database/chroma")
    memory_manager = MemoryManager(sqlite_store, vector_store)
    
    model_manager = ModelManager(sqlite_store)
    tool_registry = ToolRegistry()
    
    # Audio Pipeline
    audio_manager = AudioDeviceManager()
    stt_engine = STTEngine(audio_manager)
    tts_engine = TTSEngine(audio_manager)
    
    # 4. Instantiate Controllers
    main_controller = MainController()
    
    # Safety Gate setup
    confirmation_gate = ConfirmationGate(main_controller)
    set_confirmation_gate(confirmation_gate)
    
    conversation_engine = ConversationEngine(
        model_manager, tool_registry, confirmation_gate, sqlite_store, vector_store
    )

    chat_controller = ChatController(conversation_engine)
    voice_controller = VoiceController(
        audio_manager=audio_manager,
        stt_engine=stt_engine,
        tts_engine=tts_engine,
        conversation_engine=conversation_engine
    )
    system_controller = SystemController()

    # 5. Bind Controllers to QML Global Context
    context = engine.rootContext()
    context.setContextProperty("mainController", main_controller)
    context.setContextProperty("chatController", chat_controller)
    context.setContextProperty("voiceController", voice_controller)
    context.setContextProperty("systemController", system_controller)

    # 6. Load main QML layout
    qml_file = os.path.join(os.path.dirname(__file__), "ui", "qml", "main.qml")
    
    def handle_warnings(warnings):
        for w in warnings:
            try:
                msg = w.toString().encode(sys.stdout.encoding or 'utf-8', errors='replace').decode(sys.stdout.encoding or 'utf-8')
                print(f"[QML Warning] {msg}")
            except Exception:
                pass

    engine.warnings.connect(handle_warnings)
    
    engine.load(qml_file)

    if not engine.rootObjects():
        print("[ERROR] QML Engine failed to create root objects.")
        sys.exit(-1)

    print("[ZYRON] Core GUI loop successfully initialized.")

    sys.exit(app.exec())

if __name__ == "__main__":
    main()

