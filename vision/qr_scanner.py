# ZYRON/vision/qr_scanner.py
import cv2
from typing import Optional, Tuple
from utils.security import validate_file_path

class QRScanner:
    """
    Locates and decodes QR codes using OpenCV's built-in QRCodeDetector.
    """
    def __init__(self):
        self.detector = cv2.QRCodeDetector()

    def scan_image(self, image_path: str) -> Tuple[Optional[str], Optional[np.ndarray]]:
        """
        Reads image file and decodes QR data.
        Guarded against directory traversal.
        """
        safe_path = validate_file_path(image_path)
        img = cv2.imread(safe_path)
        if img is None:
            raise ValueError(f"Unable to read image at '{safe_path}'")

        val, pts, _ = self.detector.detectAndDecode(img)
        if val:
            return val, pts
        return None, None
