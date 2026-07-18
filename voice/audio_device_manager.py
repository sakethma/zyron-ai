# ZYRON/voice/audio_device_manager.py
import threading
from enum import Enum, auto
from PySide6.QtCore import QObject, Signal

class AudioState(Enum):
    IDLE = auto()
    LISTENING = auto()    # Wake word active
    RECORDING = auto()    # STT capturing
    THINKING = auto()     # LLM processing
    SPEAKING = auto()     # TTS playing

class AudioDeviceManager(QObject):
    """
    Arbitrates microphone and speaker access across ZYRON components.
    Strictly enforces mutual exclusion to prevent audio hardware device contention.
    Inherits QObject to emit signals that animate QML visual layers.
    """
    stateChanged = Signal(str, str) # Emits (old_state, new_state)

    def __init__(self):
        super().__init__()
        self._state = AudioState.IDLE
        self._lock = threading.Lock()
        self._active_owner: Optional[str] = None

    @property
    def state(self) -> AudioState:
        return self._state

    def transition_to(self, new_state: AudioState) -> None:
        """
        Transitions state with strict validation of transitions.
        """
        with self._lock:
            old_state = self._state
            if old_state == new_state:
                return

            # Transition verification checks
            # Allow manual override to IDLE from any state
            if new_state != AudioState.IDLE:
                if old_state == AudioState.IDLE and new_state != AudioState.LISTENING:
                    raise ValueError(f"Invalid transition from IDLE to {new_state.name}.")
                if old_state == AudioState.LISTENING and new_state != AudioState.RECORDING:
                    raise ValueError(f"Invalid transition from LISTENING to {new_state.name}.")
                if old_state == AudioState.RECORDING and new_state != AudioState.THINKING:
                    raise ValueError(f"Invalid transition from RECORDING to {new_state.name}.")
                if old_state == AudioState.THINKING and new_state != AudioState.SPEAKING:
                    raise ValueError(f"Invalid transition from THINKING to {new_state.name}.")
                if old_state == AudioState.SPEAKING and new_state not in (AudioState.LISTENING, AudioState.IDLE):
                    raise ValueError(f"Invalid transition from SPEAKING to {new_state.name}.")

            print(f"[AudioDeviceManager] Checked transition: {old_state.name} -> {new_state.name}")
            self._state = new_state
            self.stateChanged.emit(old_state.name, new_state.name)

    def acquire_mic_stream(self, requester: str) -> bool:
        """
        Locks device access. Only one component can hold mic stream.
        """
        with self._lock:
            if self._active_owner is not None and self._active_owner != requester:
                print(f"[AudioDeviceManager] Mic acquisition DENIED to '{requester}'. Active: '{self._active_owner}'")
                return False
            self._active_owner = requester
            print(f"[AudioDeviceManager] Mic stream LOCKED by '{requester}'")
            return True

    def release_mic_stream(self, requester: str):
        """
        Releases device access lock.
        """
        with self._lock:
            if self._active_owner == requester:
                self._active_owner = None
                print(f"[AudioDeviceManager] Mic stream RELEASED by '{requester}'")
