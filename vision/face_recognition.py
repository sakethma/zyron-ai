# ZYRON/vision/face_recognition.py
import numpy as np
import cv2
from typing import Optional, Tuple
from utils.security import validate_file_path

class FaceRecognizer:
    """
    Offline facial recognition using InsightFace ONNX models.
    Guarantees no raw image files are stored; only face embeddings vectors
    are pushed to ChromaDB collections for user authorization profiles.
    """
    def __init__(self, model_dir: str = "models/insightface"):
        self.model_dir = model_dir
        self.app = None

    def _lazy_init(self):
        if self.app is None:
            from insightface.app import FaceAnalysis
            # Avoid GPU requirement by default on general local setups
            self.app = FaceAnalysis(root=self.model_dir, providers=['CPUExecutionProvider'])
            self.app.prepare(ctx_id=0, det_size=(640, 640))

    def extract_embedding(self, image_path: str) -> Optional[np.ndarray]:
        """
        Loads image, runs face detection, and returns primary face vector.
        """
        safe_path = validate_file_path(image_path)
        self._lazy_init()
        
        img = cv2.imread(safe_path)
        if img is None:
            raise ValueError(f"Unable to read image at '{safe_path}'")

        faces = self.app.get(img)
        if faces:
            # Return face embedding array (shape 512,)
            return faces[0].embedding
        return None

    def compare_faces(self, embedding1: np.ndarray, embedding2: np.ndarray, threshold: float = 0.6) -> Tuple[bool, float]:
        """
        Calculates cosine similarity between face vectors.
        """
        # Cosine distance
        dot = np.dot(embedding1, embedding2)
        norm1 = np.linalg.norm(embedding1)
        norm2 = np.linalg.norm(embedding2)
        sim = dot / (norm1 * norm2) if (norm1 * norm2) > 0 else 0.0
        return sim > threshold, float(sim)
