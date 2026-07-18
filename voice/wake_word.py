# ZYRON/voice/wake_word.py
import time
import numpy as np
from .audio_device_manager import AudioDeviceManager, AudioState

# openWakeWord training steps for a custom "Hey Zyron" model:
# 1. Collect audio samples of the target wake word (~100 to 500 short clips of "Hey Zyron" in WAV format).
# 2. Gather background noise samples (fans, keyboard clicks) and negative speech clips (Common Voice).
# 3. Setup openWakeWord training environment:
#    $ git clone https://github.com/dscripka/openWakeWord.git
#    $ pip install -r openWakeWord/requirements.txt
# 4. Generate synthetic training data by blending target words with background noise.
# 5. Run the training script to export a lightweight ONNX model:
#    $ python openwakeword/scripts/train_model.py --model_name hey_zyron --output_dir ./models
# 6. Bundle the resulting 'hey_zyron.onnx' file into ZYRON/models/wakeword/hey_zyron.onnx.

class WakeWordListener:
    """
    Background voice listener powered by openWakeWord.
    Continuously listens for 'Hey Zyron' when AudioDeviceManager is in LISTENING state.
    """
    def __init__(self, device_manager: AudioDeviceManager, sensitivity: float = 0.5):
        self.device_manager = device_manager
        self.sensitivity = sensitivity
        self.running = False
        self.model = None  # Loaded lazily

    def _lazy_init(self):
        if self.model is None:
            # import openwakeword
            # from openwakeword.model import Model
            # self.model = Model(wakeword_models=['models/wakeword/hey_zyron.onnx'], inference_framework='onnx')
            pass

    def start_listening(self):
        """
        Starts the audio capture loop.
        """
        self._lazy_init()
        self.running = True
        
        # Enforce transition to LISTENING
        self.device_manager.transition_to(AudioState.LISTENING)
        self.device_manager.acquire_mic_stream("WakeWordListener")
        
        print("[WakeWordListener] openWakeWord listener active. Watching for 'Hey Zyron'...")

        while self.running:
            if self.device_manager.state != AudioState.LISTENING:
                time.sleep(0.1)
                continue
            
            # Simulated capture cycle:
            # 1. Read PCM chunks (e.g. 1280 samples) from PyAudio input device
            # 2. Feed to openWakeWord:
            #    predictions = self.model.predict(audio_chunk)
            #    confidence = predictions.get("hey_zyron", 0.0)
            
            # For demonstration, simulate wake word trigger:
            time.sleep(1.0)
            # if confidence >= self.sensitivity:
            #    self._on_wake_word_detected()
            #    break

    def stop_listening(self):
        self.running = False
        self.device_manager.release_mic_stream("WakeWordListener")
        self.device_manager.transition_to(AudioState.IDLE)

    def _on_wake_word_detected(self):
        """
        Releases mic lock and hands control over to the STT Engine.
        """
        print("[WakeWordListener] Wake word detected!")
        # Release mic stream immediately to prevent hardware contention
        self.device_manager.release_mic_stream("WakeWordListener")
        
        # Transition state to RECORDING
        self.device_manager.transition_to(AudioState.RECORDING)
