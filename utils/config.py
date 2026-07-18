# ZYRON/utils/config.py
import os
import json
from typing import Dict, Any

class Configuration:
    """
    Parses configuration files (models/config.json, settings DB, .env files)
    to feed constant variables back into active python pipelines.
    """
    def __init__(self):
        self.settings: Dict[str, Any] = {}
        self.load_env()
        self.load_model_configs()

    def load_env(self):
        """Loads environment variables."""
        # E.g. using python-dotenv load_dotenv()
        self.settings["OLLAMA_HOST"] = os.getenv("OLLAMA_HOST", "http://localhost:11434")

    def load_model_configs(self):
        """Reads static urls and download configurations."""
        config_path = "models/config.json"
        if os.path.exists(config_path):
            with open(config_path, "r") as f:
                self.settings.update(json.load(f))
