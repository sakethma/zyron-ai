# ZYRON/automation/app_launcher.py
import os
import winreg
import subprocess
import difflib
from typing import List, Dict
from ai.tool_registry import ToolRegistry

registry = ToolRegistry()

class AppLauncher:
    """
    Indexes local Windows applications by scanning the Start Menu paths
    and registry entries, enabling quick fuzzy-matched launches.
    """
    def __init__(self):
        self.app_index: Dict[str, str] = {}
        self.start_menu_paths = [
            os.path.expandvars(r"%ProgramData%\Microsoft\Windows\Start Menu\Programs"),
            os.path.expandvars(r"%AppData%\Microsoft\Windows\Start Menu\Programs")
        ]

    def rebuild_index(self):
        """
        Scans folders and Registry entries to map app names to paths.
        """
        self.app_index.clear()
        
        # 1. Scan Start Menu paths for shortcuts
        for start_path in self.start_menu_paths:
            if not os.path.exists(start_path):
                continue
            for root, _, files in os.walk(start_path):
                for file in files:
                    if file.endswith(".lnk"):
                        name_clean = file[:-4].lower()
                        self.app_index[name_clean] = os.path.join(root, file)

        # 2. Scan Registry for installed programs (Uninstall path)
        try:
            reg_key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall")
            for i in range(winreg.QueryInfoKey(reg_key)[0]):
                try:
                    sub_key_name = winreg.EnumKey(reg_key, i)
                    sub_key = winreg.OpenKey(reg_key, sub_key_name)
                    display_name, _ = winreg.QueryValueEx(sub_key, "DisplayName")
                    app_path, _ = winreg.QueryValueEx(sub_key, "InstallLocation")
                    if display_name and app_path:
                        self.app_index[display_name.lower()] = app_path
                except Exception:
                    pass
        except Exception:
            pass

    @registry.register_tool(name="launch_application", risk_level="LOW")
    def launch_application(self, app_name: str) -> str:
        """
        Fuzzy matches and launches indexed Windows application shortcuts or paths.
        Args:
            app_name: Spoken or written application name (e.g. 'notepad', 'google chrome')
        """
        if not self.app_index:
            self.rebuild_index()

        target_name = app_name.lower()
        
        # Fuzzy matching
        matches = difflib.get_close_matches(target_name, self.app_index.keys(), n=1, cutoff=0.5)
        
        if matches:
            matched_app = matches[0]
            target_path = self.app_index[matched_app]
            
            try:
                # Launch shortcut or application path natively
                # Use start command to resolve shortcuts automatically
                subprocess.Popen(f'start "" "{target_path}"', shell=True, creationflags=subprocess.DETACHED_PROCESS)
                return f"Successfully initiated process for '{matched_app}'."
            except Exception as e:
                return f"Failed to execute app shortcut '{matched_app}': {str(e)}"
        
        # Fallback: direct start command execution
        try:
            subprocess.Popen(f'start "" "{app_name}"', shell=True, creationflags=subprocess.DETACHED_PROCESS)
            return f"Attempted process boot for '{app_name}' via terminal fallback."
        except Exception as e:
            return f"Failed to locate application '{app_name}': {str(e)}"
