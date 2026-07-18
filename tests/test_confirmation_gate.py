# ZYRON/tests/test_confirmation_gate.py
import unittest
from unittest.mock import MagicMock
import threading
import time
from ai.confirmation_gate import ConfirmationGate

class TestConfirmationGate(unittest.TestCase):
    def setUp(self):
        # Mock main controller QObject
        self.mock_controller = MagicMock()
        self.gate = ConfirmationGate(self.mock_controller)

    def test_low_risk_action_executes_immediately(self):
        """LOW risk tools must bypass safety queries and return True instantly."""
        result = self.gate.evaluate_and_gate("adjust_volume", {"level": 60}, "LOW")
        self.assertTrue(result)
        self.mock_controller.requestSafetyConfirmation.emit.assert_not_called()

    def test_high_risk_action_blocks_without_approval(self):
        """HIGH risk tools must trigger PySide6 signals and return False if user rejects."""
        # Set up mock resolution callback simulation
        def simulate_ui_rejection(*args):
            # Resolve the gate with False
            self.gate._on_ui_resolved(False)

        self.mock_controller.requestSafetyConfirmation.emit.side_effect = simulate_ui_rejection
        
        result = self.gate.evaluate_and_gate("shutdown_system", {}, "HIGH")
        self.assertFalse(result)
        self.mock_controller.requestSafetyConfirmation.emit.assert_called_once()

    def test_high_risk_action_succeeds_with_approval(self):
        """HIGH risk tools must return True if user approves."""
        def simulate_ui_approval(*args):
            self.gate._on_ui_resolved(True)

        self.mock_controller.requestSafetyConfirmation.emit.side_effect = simulate_ui_approval
        
        result = self.gate.evaluate_and_gate("shutdown_system", {}, "HIGH")
        self.assertTrue(result)

    def test_timeout_auto_cancels_pending_confirmation(self):
        """HIGH risk tools must auto-cancel (return False) if the user does not respond within timeout (mocked)."""
        # Set timeout low for fast tests inside gate
        orig_wait = self.gate._resolution_event.wait
        
        # Override wait to simulate timeout instantly
        def mock_wait(timeout=None):
            return False # Timed out
            
        self.gate._resolution_event.wait = mock_wait
        
        result = self.gate.evaluate_and_gate("restart_system", {}, "HIGH")
        self.assertFalse(result)

if __name__ == "__main__":
    unittest.main()
