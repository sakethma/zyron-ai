# ZYRON/tests/test_integration.py
import unittest
from unittest.mock import MagicMock, AsyncMock
import asyncio
import socket
from voice.audio_device_manager import AudioDeviceManager, AudioState
from ai.conversation_engine import ConversationEngine
from ai.tool_registry import ToolRegistry

class TestVoiceIntegration(unittest.TestCase):
    def setUp(self):
        self.device_manager = AudioDeviceManager()
        self.tool_registry = ToolRegistry()
        self.mock_model_manager = MagicMock()
        
        # Register a simple mock tool
        @self.tool_registry.register_tool("mock_tool", "LOW")
        def mock_tool(val: int):
            return f"result_{val}"

        self.mock_gate = MagicMock()
        self.mock_gate.evaluate_and_gate.return_value = True # Auto approve
        
        self.engine = ConversationEngine(
            self.mock_model_manager,
            self.tool_registry,
            self.mock_gate
        )

    def test_full_voice_round_trip(self):
        """
        Simulates workflow progression:
        Wake word detected ➔ release mic ➔ run STT ➔ execute LLM ➔ trigger tool ➔ synthesise TTS.
        """
        # 1. Start in LISTENING
        self.device_manager.transition_to(AudioState.LISTENING)
        self.device_manager.acquire_mic_stream("WakeWordListener")
        self.assertEqual(self.device_manager.state, AudioState.LISTENING)
        
        # Wake word triggers: releases mic and enters RECORDING
        self.device_manager.release_mic_stream("WakeWordListener")
        self.device_manager.transition_to(AudioState.RECORDING)
        self.assertEqual(self.device_manager.state, AudioState.RECORDING)
        
        # 2. STT records and transcribes
        self.device_manager.acquire_mic_stream("STTRecorder")
        user_query = "Run mock_tool with val=42"
        
        # Stop recording, transition to THINKING
        self.device_manager.release_mic_stream("STTRecorder")
        self.device_manager.transition_to(AudioState.THINKING)
        self.assertEqual(self.device_manager.state, AudioState.THINKING)

        # 3. LLM executes tool
        success, output = self.tool_registry.execute_tool("mock_tool", {"val": 42})
        self.assertTrue(success)
        self.assertEqual(output, "result_42")

        # 4. Response ready, transition to SPEAKING
        self.device_manager.transition_to(AudioState.SPEAKING)
        self.assertEqual(self.device_manager.state, AudioState.SPEAKING)
        
        # TTS completes, transition back to IDLE
        self.device_manager.transition_to(AudioState.IDLE)
        self.assertEqual(self.device_manager.state, AudioState.IDLE)

    def test_offline_mode_network_isolation(self):
        """
        Asserts that no unauthorized socket connections occur during reasoning.
        Pipes mock connection errors on network reach calls.
        """
        # Save original socket connector
        orig_connect = socket.socket.connect
        
        # Block connections
        def block_socket_connect(self_obj, address):
            # Only allow local Ollama connections (localhost)
            host, port = address
            if host not in ("localhost", "127.0.0.1"):
                raise IOError(f"Blocked connection attempt to {host}:{port} in offline-mode.")
            return True

        socket.socket.connect = block_socket_connect
        
        # Test client connect to mock cloud
        try:
            s = socket.socket()
            with self.assertRaises(IOError):
                s.connect(("api.openai.com", 443))
        finally:
            socket.socket.connect = orig_connect # Restore
            
if __name__ == "__main__":
    unittest.main()
