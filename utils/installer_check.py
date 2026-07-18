# ZYRON/utils/installer_check.py
import sys
import os
import subprocess
import shutil
import requests
from typing import Dict, Any, List

class EnvironmentVerifier:
    """
    Validates host workspace environment before ZYRON UI boot up.
    Returns status checklists and installation commands.
    """
    def __init__(self):
        self.results: Dict[str, Any] = {}

    def run_all_checks(self) -> Dict[str, Any]:
        """Runs checks across core requirements."""
        self.results = {
            "python": self.check_python(),
            "git": self.check_git(),
            "ollama_running": self.check_ollama_running(),
            "ollama_models": self.check_models_pulled(),
            "ffmpeg": self.check_ffmpeg(),
            "piper_assets": self.check_piper_assets(),
        }
        return self.results

    def check_python(self) -> Dict[str, Any]:
        passed = sys.version_info >= (3, 12)
        version_str = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
        return {
            "passed": passed,
            "current": version_str,
            "required": ">= 3.12",
            "instruction": "Download and install Python 3.12+ from python.org or via: winget install Python.Python.3.12"
        }

    def check_git(self) -> Dict[str, Any]:
        git_path = shutil.which("git")
        passed = git_path is not None
        return {
            "passed": passed,
            "instruction": "Install Git via Windows Package Manager: winget install --id Git.Git -e --source winget"
        }

    def check_ollama_running(self) -> Dict[str, Any]:
        url = "http://localhost:11434/api/tags"
        passed = False
        try:
            r = requests.get(url, timeout=2)
            passed = (r.status_code == 200)
        except Exception:
            pass

        return {
            "passed": passed,
            "instruction": "Download Ollama from https://ollama.com or execute: winget install Ollama"
        }

    def check_models_pulled(self) -> Dict[str, Any]:
        url = "http://localhost:11434/api/tags"
        downloaded_models = []
        required = ["gemma3:4b", "qwen2.5:3b", "llama3.2:3b", "phi3:mini"]
        passed = False
        
        try:
            r = requests.get(url, timeout=2)
            if r.status_code == 200:
                models_data = r.json().get("models", [])
                downloaded_models = [m["name"].split(":")[0] for m in models_data]
                # Check if at least one target model exists
                for req in required:
                    req_name = req.split(":")[0]
                    if req_name in downloaded_models:
                        passed = True
                        break
        except Exception:
            pass

        return {
            "passed": passed,
            "current": downloaded_models,
            "required": f"At least one of {required}",
            "instruction": "Pull the default Gemma model: ollama pull gemma3:4b"
        }

    def check_ffmpeg(self) -> Dict[str, Any]:
        ffmpeg_path = shutil.which("ffmpeg")
        passed = ffmpeg_path is not None
        return {
            "passed": passed,
            "instruction": "Install FFmpeg for audio processing: winget install --id Gyan.FFmpeg -e"
        }

    def check_piper_assets(self) -> Dict[str, Any]:
        target_voice = "models/piper-voices/en_US-lessac-medium.onnx"
        passed = os.path.exists(target_voice)
        return {
            "passed": passed,
            "instruction": "Download voice ONNX and config from config.json registry, saving to models/piper-voices/"
        }

if __name__ == "__main__":
    verifier = EnvironmentVerifier()
    results = verifier.run_all_checks()
    print("Verification results:")
    for key, value in results.items():
        status = "PASSED" if value["passed"] else "FAILED"
        print(f"[{status}] {key}")
        if not value["passed"]:
            print(f"  Fix instruction: {value['instruction']}")
