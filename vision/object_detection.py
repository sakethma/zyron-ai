# ZYRON/vision/object_detection.py
import cv2
import numpy as np
from typing import List, Dict, Any
from utils.security import validate_file_path

class ObjectDetector:
    """
    Offline object detector using YOLO v8/v10 in ONNX format.
    Kept behind a disabled-by-default feature flag to conserve local CPU cycles.
    """
    def __init__(self, model_path: str = "models/yolov8n.onnx", enabled: bool = False):
        self.model_path = model_path
        self.enabled = enabled
        self.session = None

    def _lazy_init(self):
        if not self.enabled:
            raise PermissionError("YOLO Object detection is currently disabled in Settings (high CPU cost).")
        
        if self.session is None:
            import onnxruntime as ort
            self.session = ort.InferenceSession(self.model_path, providers=['CPUExecutionProvider'])

    def detect_objects(self, image_path: str) -> List[Dict[str, Any]]:
        """
        Runs object detection on image if enabled.
        """
        safe_path = validate_file_path(image_path)
        self._lazy_init()
        
        img = cv2.imread(safe_path)
        # Preprocessing, ONNX inference, bounding boxes parsing
        # Stub returned if features flag is toggled on
        return [{"label": "dummy_detection", "confidence": 0.85, "bbox": [100, 100, 200, 200]}]
