# ZYRON/vision/ocr.py
from typing import List, Dict, Any
from utils.security import validate_file_path

class OCREngine:
    """
    Offline Optical Character Recognition (OCR) scanner using EasyOCR.
    Requires no native compiler toolchains (Tesseract-free).
    """
    def __init__(self, languages: List[str] = None):
        self.languages = languages or ["en"]
        self.reader = None

    def _lazy_init(self):
        if self.reader is None:
            import easyocr
            self.reader = easyocr.Reader(self.languages, gpu=False)

    def extract_text_from_file(self, file_path: str) -> str:
        """
        Reads image file and returns recognized text.
        Guarded against directory traversal.
        """
        safe_path = validate_file_path(file_path)
        self._lazy_init()
        results = self.reader.readtext(safe_path)
        return "\n".join([res[1] for res in results])

    def extract_text_with_coordinates(self, file_path: str) -> List[Dict[str, Any]]:
        """
        Reads image file and returns detailed segments with bounding boxes.
        """
        safe_path = validate_file_path(file_path)
        self._lazy_init()
        results = self.reader.readtext(safe_path)
        
        parsed = []
        for box, text, confidence in results:
            parsed.append({
                "text": text,
                "bbox": [[int(coord[0]), int(coord[1])] for coord in box],
                "confidence": float(confidence)
            })
        return parsed
