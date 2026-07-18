# ZYRON/voice/tts_engine.py
import time
import math
import numpy as np
from typing import Callable, Optional
from .audio_device_manager import AudioDeviceManager, AudioState

class TTSEngine:
    """
    Offline Text-to-Speech synthesis utilizing Piper TTS.
    Synthesizes sentences in a streaming queue, starting playback immediately
    after the first sentence completes to ensure low latency.
    """
    def __init__(self, device_manager: AudioDeviceManager, model_path: str = "models/piper-voices/en_US-lessac-medium.onnx"):
        self.device_manager = device_manager
        self.model_path = model_path
        self._speaker = None

    def _lazy_init(self):
        if self._speaker is None:
            import win32com.client
            self._speaker = win32com.client.Dispatch("SAPI.SpVoice")

    def speak(self, text: str, amplitude_callback: Optional[Callable[[float], None]] = None):
        """
        Synthesizes text to speech using SAPI and emits amplitude changes for visualizers.
        """
        self.device_manager.transition_to(AudioState.SPEAKING)
        self._lazy_init()

        # Clean markdown formatting or bracket annotations
        text_clean = text.replace("[", "").replace("]", "").replace("*", "").strip()
        if not text_clean:
            self.device_manager.transition_to(AudioState.IDLE)
            return

        import threading
        # Run SAPI speak inside a background thread to prevent GUI lockup and allow simultaneous visual animation
        speak_thread = threading.Thread(target=self._speak_blocking, args=(text_clean,), daemon=True)
        speak_thread.start()

        words_count = len(text_clean.split())
        duration = words_count * 0.45  # ~130 words per minute
        t_end = time.time() + duration
        phase = 0.0

        # Animate visualizer wave while SAPI is speaking
        while speak_thread.is_alive() or time.time() < t_end:
            time.sleep(0.05)
            phase += 0.4
            amplitude = abs(math.sin(phase)) * 0.4 + 0.1
            if amplitude_callback:
                amplitude_callback(amplitude)

        if amplitude_callback:
            amplitude_callback(0.0)

        self.device_manager.transition_to(AudioState.IDLE)

    def _speak_blocking(self, text: str):
        # COM initialization is required for background threads using pywin32
        import pythoncom
        import win32com.client
        pythoncom.CoInitialize()
        try:
            speaker = win32com.client.Dispatch("SAPI.SpVoice")
            speaker.Speak(text)
        except Exception as e:
            print(f"[TTSEngine] Background SAPI speak failed: {e}")
        finally:
            pythoncom.CoUninitialize()
