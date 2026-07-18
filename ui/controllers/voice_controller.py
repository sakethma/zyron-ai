# ZYRON/ui/controllers/voice_controller.py
from PySide6.QtCore import QObject, Signal, Slot, Property
import threading
import time
import asyncio
import numpy as np
from voice.audio_device_manager import AudioState

class VoiceController(QObject):
    """
    Exposes sound levels, wake states, and waveform values to the Voice panel.
    Coordinates the background listening and speaking voice loops.
    """
    stateChanged = Signal(str)
    volumeLevelChanged = Signal(float)
    lastQueryChanged = Signal()
    lastReplyChanged = Signal()

    def __init__(self, audio_manager=None, stt_engine=None, tts_engine=None, conversation_engine=None, parent=None):
        super().__init__(parent)
        self.audio_manager = audio_manager
        self.stt_engine = stt_engine
        self.tts_engine = tts_engine
        self.conversation_engine = conversation_engine

        self._voice_state = "IDLE"
        self._input_volume = 0.0
        self._last_query = ""
        self._last_reply = ""
        self._running = False
        self._voice_thread = None

        if self.audio_manager:
            self.audio_manager.stateChanged.connect(self._on_audio_state_change)
            self._voice_state = self.audio_manager.state.name

    @Property(str, notify=stateChanged)
    def voiceState(self) -> str:
        return self._voice_state

    @Property(float, notify=volumeLevelChanged)
    def inputVolume(self) -> float:
        return self._input_volume

    @inputVolume.setter
    def inputVolume(self, val: float):
        if self._input_volume != val:
            self._input_volume = val
            self.volumeLevelChanged.emit(self._input_volume)

    @Property(str, notify=lastQueryChanged)
    def lastQuery(self) -> str:
        return self._last_query

    @Property(str, notify=lastReplyChanged)
    def lastReply(self) -> str:
        return self._last_reply

    @Slot()
    def toggleVoiceSession(self):
        """Starts or forces stop on manual voice query mode."""
        print(f"[VoiceController] Toggling voice session. Running state: {self._running}")
        if not self._running:
            self._running = True
            self._voice_thread = threading.Thread(target=self._run_voice_loop, daemon=True)
            self._voice_thread.start()
        else:
            self._running = False
            if self.audio_manager:
                self.audio_manager.transition_to(AudioState.IDLE)
            print("[VoiceController] Voice session requested to STOP.")

    def _on_audio_state_change(self, old_state: str, new_state: str):
        self._voice_state = new_state
        self.stateChanged.emit(self._voice_state)

    def _run_voice_loop(self):
        print("[VoiceController] Background voice loop started.")
        
        # Start mic volume visualization thread if recording or listening
        visual_thread = threading.Thread(target=self._run_volume_visualizer, daemon=True)
        visual_thread.start()

        # Create event loop for this thread (needed to run conversation engine process_turn)
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)

        try:
            while self._running:
                # --- PHASE 1: LISTENING (Wake Word) ---
                print("[VoiceController] Phase 1: LISTENING")
                if not self.audio_manager:
                    break
                self.audio_manager.transition_to(AudioState.LISTENING)
                self.audio_manager.acquire_mic_stream("WakeWordListener")

                # Mock wake word listener: wait for 3 seconds or until stopped
                t_end = time.time() + 3.0
                while time.time() < t_end and self._running and self.audio_manager.state == AudioState.LISTENING:
                    time.sleep(0.1)

                if not self._running or self.audio_manager.state != AudioState.LISTENING:
                    break

                print("[VoiceController] Wake word triggered! Transitioning to recording.")
                self.audio_manager.release_mic_stream("WakeWordListener")

                # --- PHASE 2: RECORDING (STT) ---
                print("[VoiceController] Phase 2: RECORDING")
                # Transition to RECORDING and run transcription
                query = None
                if self.stt_engine:
                    query = self.stt_engine.record_and_transcribe()
                else:
                    self.audio_manager.transition_to(AudioState.RECORDING)
                    time.sleep(2.0)
                    self.audio_manager.transition_to(AudioState.THINKING)
                    query = "Who is ZYRON?"

                if not self._running:
                    break

                if not query:
                    print("[VoiceController] STT returned no query. Retrying loop.")
                    self.audio_manager.transition_to(AudioState.IDLE)
                    time.sleep(0.5)
                    continue

                self._last_query = query
                self.lastQueryChanged.emit()

                # --- PHASE 3: THINKING (LLM) ---
                print(f"[VoiceController] Phase 3: THINKING. Query: {query}")
                reply_text = "I am Zyron, your local offline AI assistant."
                if self.conversation_engine:
                    try:
                        # process_turn is async, run it in our thread event loop
                        reply_text = loop.run_until_complete(self._query_llm(query))
                    except Exception as e:
                        print(f"[VoiceController] LLM query error: {e}")
                        reply_text = f"Error querying local intelligence: {e}"

                self._last_reply = reply_text
                self.lastReplyChanged.emit()

                if not self._running:
                    break

                # --- PHASE 4: SPEAKING (TTS) ---
                print(f"[VoiceController] Phase 4: SPEAKING. Reply: {reply_text}")
                self.audio_manager.transition_to(AudioState.SPEAKING)
                if self.tts_engine:
                    # Speak is blocking, but it triggers amplitude_callback to animate wave
                    def amp_cb(v):
                        self.inputVolume = v
                    self.tts_engine.speak(reply_text, amplitude_callback=amp_cb)
                else:
                    # Mock speaking delay
                    for i in range(20):
                        if not self._running:
                            break
                        self.inputVolume = abs(np.sin(i * 0.5)) * 0.5 + 0.1
                        time.sleep(0.1)
                    self.inputVolume = 0.0

                if not self._running:
                    break

                # Go back to IDLE briefly before next wake cycle
                self.audio_manager.transition_to(AudioState.IDLE)
                time.sleep(1.0)

        except Exception as e:
            print(f"[VoiceController] Voice loop crashed: {e}")
        finally:
            self._running = False
            if self.audio_manager:
                try:
                    self.audio_manager.release_mic_stream("WakeWordListener")
                    self.audio_manager.release_mic_stream("STTRecorder")
                except Exception:
                    pass
                self.audio_manager.transition_to(AudioState.IDLE)
            self.inputVolume = 0.0
            loop.close()
            print("[VoiceController] Voice loop finished.")

    async def _query_llm(self, query: str) -> str:
        full_reply = ""
        # Process turn with default conversation id
        async for chunk in self.conversation_engine.process_turn(query, "voice_conversation"):
            if chunk.content:
                full_reply += chunk.content
        return full_reply

    def _run_volume_visualizer(self):
        """
        Calculates audio level from microphone or falls back to sine wave
        whenever ZYRON is listening or recording to update visual waveform.
        """
        import pyaudio
        p = pyaudio.PyAudio()
        stream = None
        try:
            stream = p.open(
                format=pyaudio.paInt16,
                channels=1,
                rate=16000,
                input=True,
                frames_per_buffer=1024
            )
        except Exception as e:
            print(f"[VoiceController] Could not open real mic stream: {e}. Using simulated waveform.")

        phase = 0.0
        while self._running:
            state = self._voice_state
            if state in ("LISTENING", "RECORDING"):
                if stream:
                    try:
                        data = stream.read(1024, exception_on_overflow=False)
                        shorts = np.frombuffer(data, dtype=np.int16).astype(np.float32)
                        rms = np.sqrt(np.mean(shorts**2))
                        # Normalize and boost
                        self.inputVolume = min(rms / 1000.0, 1.0)
                    except Exception:
                        # Fallback if reading fails
                        phase += 0.3
                        self.inputVolume = abs(np.sin(phase)) * 0.3 + 0.05
                else:
                    phase += 0.3
                    self.inputVolume = abs(np.sin(phase)) * 0.3 + 0.05
            elif state != "SPEAKING":
                self.inputVolume = 0.0

            time.sleep(0.05)

        if stream:
            try:
                stream.stop_stream()
                stream.close()
            except Exception:
                pass
        p.terminate()
