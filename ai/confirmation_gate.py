# ZYRON/ai/confirmation_gate.py
import threading
from enum import Enum, auto
from typing import Dict, Any

class RiskLevel(Enum):
    LOW = auto()
    HIGH = auto()

class ConfirmationGate:
    """
    Manages safety gates for tool executions.
    Pauses background AI thread when a HIGH-risk action is requested,
    notifying the main controller UI to prompt the user.
    """
    def __init__(self, main_controller=None):
        self.main_controller = main_controller
        self._resolution_event = threading.Event()
        self._approved = False

    def evaluate_and_gate(self, tool_name: str, arguments: Dict[str, Any], risk_level: str) -> bool:
        """
        Gates the execution based on risk.
        Returns:
            bool: True if allowed/approved, False if denied/timed out.
        """
        if risk_level == "LOW":
            return True

        print(f"[ConfirmationGate] Intercepted HIGH-risk tool: '{tool_name}' with args {arguments}")
        
        # Reset event flags
        self._resolution_event.clear()
        self._approved = False

        if self.main_controller:
            # Connect callback to receive UI response
            self.main_controller.safetyGateResolved.connect(self._on_ui_resolved)
            
            # Emit signal to render overlay dialog in QML
            args_str = str(arguments)
            self.main_controller.requestSafetyConfirmation.emit(tool_name, args_str)
            
            # Wait for user input or 30-second timeout
            timed_out = not self._resolution_event.wait(timeout=30.0)
            
            # Clean up connection
            try:
                self.main_controller.safetyGateResolved.disconnect(self._on_ui_resolved)
            except Exception:
                pass

            if timed_out:
                print(f"[ConfirmationGate] Action '{tool_name}' TIMED OUT after 30s. Auto-cancelling.")
                return False

            print(f"[ConfirmationGate] Action '{tool_name}' approval status resolved: {self._approved}")
            return self._approved

        # In case no UI controller is bound, block execution for safety
        print("[ConfirmationGate] No UI controller bound. Blocking HIGH-risk action.")
        return False

    def _on_ui_resolved(self, approved: bool):
        """Callback invoked from MainController when user clicks Approve/Deny."""
        self._approved = approved
        self._resolution_event.set()
