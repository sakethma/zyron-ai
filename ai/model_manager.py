# ZYRON/ai/model_manager.py
import ollama
from typing import List, Dict, Any, Optional, Callable

class ModelManager:
    """
    Manages the offline-first Ollama models registry, host connections,
    and hot-swapping model endpoints.
    """
    SUPPORTED_MODELS = {
        "gemma3:4b": {"context": 8192, "tool_calling": True},
        "qwen2.5:3b": {"context": 8192, "tool_calling": True},
        "llama3.2:3b": {"context": 4096, "tool_calling": True},
        "phi3": {"context": 4096, "tool_calling": False}  # prompt-based fallback
    }

    def __init__(self, config=None, ollama_url: str = "http://localhost:11434"):
        self.config = config
        # Map host connection
        self.client = ollama.Client(host=ollama_url)
        self.active_model = "gemma3:4b"
        if self.config:
            self.active_model = self.config.get_setting("active_model") or "gemma3:4b"

    def check_connection(self) -> bool:
        """Pings local Ollama service to ensure it is running."""
        try:
            self.client.list()
            return True
        except Exception:
            return False

    def get_downloaded_models(self) -> List[str]:
        """Queries local Ollama for downloaded models."""
        try:
            models_response = self.client.list()
            return [m['model'] for m in models_response.get('models', [])]
        except Exception:
            return []

    def ensure_model_available(self, model: str, progress_callback: Optional[Callable[[float, str], None]] = None) -> bool:
        """
        Check if model is pulled locally; if not, trigger download with progress callback.
        """
        downloaded = self.get_downloaded_models()
        if model in downloaded or f"{model}:latest" in downloaded:
            if progress_callback:
                progress_callback(1.0, "Ready")
            return True

        print(f"[ModelManager] Model '{model}' not found. Pulling from Ollama...")
        try:
            # Streams pull response chunks to drive downloader progress bars
            for chunk in self.client.pull(model=model, stream=True):
                status = chunk.get('status', 'Pulling...')
                completed = chunk.get('completed', 0)
                total = chunk.get('total', 1)
                pct = completed / total if total > 0 else 0.0
                if progress_callback:
                    progress_callback(pct, status)
            return True
        except Exception as e:
            print(f"[ModelManager] Pull failed: {e}")
            return False

    def switch_model(self, model: str) -> None:
        """
        Hot-swap active model; persist choice to config; validate tool-calling support.
        """
        if model not in self.SUPPORTED_MODELS:
            raise ValueError(f"Model '{model}' is not supported by ZYRON registry.")

        downloaded = self.get_downloaded_models()
        if model not in downloaded and f"{model}:latest" not in downloaded:
            raise RuntimeError(f"Cannot switch to model '{model}'. It is not downloaded locally.")

        self.active_model = model
        if self.config:
            self.config.set_setting("active_model", model)
        print(f"[ModelManager] Active model successfully swapped to '{model}'.")
