# ZYRON/ui/controllers/main_controller.py
from PySide6.QtCore import QObject, Signal, Slot, Property

class MainController(QObject):
    """
    Primary interface exposing core ZYRON states, actions, and security gate
    confirmation signals to the main QML view.
    """
    stateChanged = Signal(str)
    requestSafetyConfirmation = Signal(str, str)  # Emits (tool_name, arguments_desc)
    safetyGateResolved = Signal(bool)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._current_view = "dashboard"
        self._status = "Online"

    @Property(str, notify=stateChanged)
    def currentView(self) -> str:
        return self._current_view

    @currentView.setter
    def currentView(self, view_name: str):
        if self._current_view != view_name:
            self._current_view = view_name
            self.stateChanged.emit("view")

    @Property(str, notify=stateChanged)
    def status(self) -> str:
        return self._status

    @Slot(str)
    def navigateTo(self, view_name: str):
        """Changes the current panel display in QML."""
        self.currentView = view_name
        print(f"[MainController] Navigating to page: {view_name}")

    @Slot(bool)
    def resolveSafetyGate(self, approved: bool):
        """Called from QML safety confirmation dialog click."""
        print(f"[MainController] Safety gate resolved: {approved}")
        self.safetyGateResolved.emit(approved)
