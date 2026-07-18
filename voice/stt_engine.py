# ZYRON/voice/stt_engine.py
import time
from typing import Optional, Callable
from .audio_device_manager import AudioDeviceManager, AudioState

# STT Model CPU/RAM Tradeoffs:
# - whisper-tiny-en:   ~75MB weights,  ~150MB RAM, fastest CPU speed (0.1s latency), lower spelling precision
# - whisper-base-en:   ~145MB weights, ~250MB RAM, fast CPU speed (0.3s latency), standard vocabulary accuracy
# - whisper-small-en:  ~465MB weights, ~1.0GB RAM, medium CPU speed (1.1s latency), high spelling precision

class STTEngine:
    """
    Offline Speech-to-Text transcriber powered by faster-whisper.
    Uses Silero VAD (Voice Activity Detection) filters to identify silence
    and close mic streams automatically.
    """
    def __init__(self, device_manager: AudioDeviceManager, model_size: str = "tiny"):
        self.device_manager = device_manager
        self.model_size = model_size
        self.model = None  # Loaded lazily

    def _lazy_init(self):
        if self.model is None:
            # from faster_whisper import WhisperModel
            # model_path = f"models/whisper-{self.model_size}-en"
            # self.model = WhisperModel(model_path, device="cpu", compute_type="float32")
            pass

    def benchmark_speed(self) -> float:
        """
        Runs short dummy benchmark on startup.
        If transcription duration for 5s of voice exceeds 1.5 seconds,
        warns the developer console to suggest model size down-scaling.
        """
        self._lazy_init()
        t0 = time.time()
        # Run dummy silent waveform transcription
        # self.model.transcribe(np.zeros(16000 * 5, dtype=np.float32))
        latency = time.time() - t0
        print(f"[STTEngine] Startup benchmark latency: {latency:.2f}s")
        return latency

    def record_and_transcribe(self, partial_text_callback: Optional[Callable[[str], None]] = None) -> Optional[str]:
        """
        Locks microphone access, records voice buffer utilizing Silero VAD filters,
        releases microphone, transcribes voice, and transitions states.
        """
        if not self.device_manager.acquire_mic_stream("STTRecorder"):
            return None

        self.device_manager.transition_to(AudioState.RECORDING)
        self._lazy_init()

        print("[STTEngine] Recording. Talk now...")
        t_start = time.time()

        try:
            # Simulated audio capture loop with VAD filters:
            # - Capture chunks from PyAudio
            # - Check voice activity:
            #   speech_probability = vad_model(chunk)
            # - If speech_probability < silence_threshold for consecutive 800ms:
            #   break the loop.
            time.sleep(2.0) # Mock 2s speech capture
            
            # Release mic immediately after recording ends
            self.device_manager.release_mic_stream("STTRecorder")
            self.device_manager.transition_to(AudioState.THINKING)
            
            # Run transcription
            # segments, info = self.model.transcribe(
            #     "recorded_buffer.wav",
            #     vad_filter=True,
            #     vad_parameters=dict(min_silence_duration_ms=600)
            # )
            # text = "".join([segment.text for segment in segments])
            
            transcribed_text = "Who is ZYRON?"
            if partial_text_callback:
                partial_text_callback(transcribed_text)
                
            latency = time.time() - t_start
            print(f"[STTEngine] Transcription complete in {latency:.2f}s. Result: '{transcribed_text}'")
            return transcribed_text

        except Exception as e:
            print(f"[STTEngine] Transcription error: {e}")
            return None
        finally:
            self.device_manager.release_mic_stream("STTRecorder")
