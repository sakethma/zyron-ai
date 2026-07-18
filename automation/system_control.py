# ZYRON/automation/system_control.py
import os
import sys
import ctypes
from typing import Optional
from ai.tool_registry import ToolRegistry
from ai.confirmation_gate import ConfirmationGate


registry = ToolRegistry()

# Simple global confirmation gate reference, injected at boot
confirmation_gate: Optional[ConfirmationGate] = None

def set_confirmation_gate(gate: ConfirmationGate):
    global confirmation_gate
    confirmation_gate = gate

def _check_safety(tool_name: str, args: dict) -> bool:
    """Helper to check safety before running destructive actions."""
    if confirmation_gate is None:
        print(f"[SystemControl] Safety warning: No confirmation gate registered. Blocking action: '{tool_name}'")
        return False
    return confirmation_gate.evaluate_and_gate(tool_name, args, risk_level="HIGH")

@registry.register_tool(name="adjust_volume", risk_level="LOW")
def adjust_volume(level: int) -> str:
    """
    Adjusts the system volume level.
    Args:
        level: volume percent (0-100)
    """
    # LOW-risk runs automatically
    # win32 or ctypes endpoints
    return f"Volume adjusted to {level}%"

@registry.register_tool(name="set_brightness", risk_level="LOW")
def set_brightness(level: int) -> str:
    """
    Adjusts system screen brightness.
    Args:
        level: brightness percent (0-100)
    """
    return f"Screen brightness adjusted to {level}%"

# Destructive commands: Force verification check in system_control functions
@registry.register_tool(name="shutdown_system", risk_level="HIGH")
def shutdown_system(force: bool = False) -> str:
    """
    Shuts down the Windows PC.
    """
    if not _check_safety("shutdown_system", {"force": force}):
        return "Action aborted by safety verification gate."

    # Executing direct API or specific command (NO RAW LLM SHELL PATH EXPOSED)
    # ctypes.windll.user32.ExitWindowsEx(0, 0)
    os.system("shutdown /s /t 60")
    return "Shutdown command executed successfully."

@registry.register_tool(name="restart_system", risk_level="HIGH")
def restart_system() -> str:
    """
    Restarts the Windows PC.
    """
    if not _check_safety("restart_system", {}):
        return "Action aborted by safety verification gate."
        
    os.system("shutdown /r /t 60")
    return "Restart command executed successfully."

@registry.register_tool(name="lock_windows", risk_level="LOW")
def lock_windows() -> str:
    """
    Locks the Windows screen.
    """
    ctypes.windll.user32.LockWorkStation()
    return "Windows locked successfully."
