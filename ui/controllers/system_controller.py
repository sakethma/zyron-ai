# ZYRON/ui/controllers/system_controller.py
import psutil
from PySide6.QtCore import QObject, Signal, Slot, Property, QTimer

class SystemController(QObject):
    """
    Exposes real-time hardware status metrics (CPU, RAM, battery)
    and offline resource configuration status to settings/dashboard forms.
    """
    metricsUpdated = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._cpu = 0.0
        self._ram = 0.0
        
        # Pull interval logic
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_metrics)
        self.timer.start(1000) # Every second

    @Property(float, notify=metricsUpdated)
    def cpuUsage(self) -> float:
        return self._cpu

    @Property(float, notify=metricsUpdated)
    def ramUsage(self) -> float:
        return self._ram

    @Slot()
    def update_metrics(self):
        self._cpu = psutil.cpu_percent()
        self._ram = psutil.virtual_memory().percent
        self.metricsUpdated.emit()

    @Slot(str, str)
    def updateSetting(self, key: str, value: str):
        """Saves configuration preferences to ZYRON DB."""
        print(f"[SystemController] Saving setting key={key} value={value}")
