# ZYRON/tests/test_audio_device_manager.py
import unittest
from voice.audio_device_manager import AudioDeviceManager, AudioState

class TestAudioDeviceManager(unittest.TestCase):
    def setUp(self):
        self.manager = AudioDeviceManager()

    def test_invalid_state_transition_rejected(self):
        """AudioState transitions must enforce state validation tables."""
        # Starts in IDLE
        self.assertEqual(self.manager.state, AudioState.IDLE)
        
        # Valid: IDLE -> LISTENING
        self.manager.transition_to(AudioState.LISTENING)
        self.assertEqual(self.manager.state, AudioState.LISTENING)

        # Invalid: LISTENING -> SPEAKING (Cannot skip thinking/recording)
        with self.assertRaises(ValueError):
            self.manager.transition_to(AudioState.SPEAKING)

    def test_mutually_exclusive_audio_states(self):
        """Microphone streams must enforce single-owner exclusion policies."""
        # Transition to LISTENING
        self.manager.transition_to(AudioState.LISTENING)
        
        # Wake word listener locks mic
        res1 = self.manager.acquire_mic_stream("WakeWordListener")
        self.assertTrue(res1)
        
        # STT tries locking mic: must fail due to contention
        res2 = self.manager.acquire_mic_stream("STTRecorder")
        self.assertFalse(res2)
        
        # Release and switch states
        self.manager.release_mic_stream("WakeWordListener")
        self.manager.transition_to(AudioState.RECORDING)
        
        # Now STT recorder can lock it
        res3 = self.manager.acquire_mic_stream("STTRecorder")
        self.assertTrue(res3)

    def test_manual_idle_override(self):
        """Manual aborts to IDLE must be allowed from any active state."""
        self.manager.transition_to(AudioState.LISTENING)
        self.manager.transition_to(AudioState.RECORDING)
        
        # Force IDLE
        self.manager.transition_to(AudioState.IDLE)
        self.assertEqual(self.manager.state, AudioState.IDLE)

if __name__ == "__main__":
    unittest.main()
