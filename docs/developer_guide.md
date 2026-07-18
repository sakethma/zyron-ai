# ZYRON Developer Guide

This document describes how to extend ZYRON with custom plugins and register new capabilities to the offline AI core.

---

## 🔌 Extensible Plugin API

All custom skills inherit from the abstract base class `ZyronPlugin` located in `plugins/plugin_base.py`.

### Plugin Interface
```python
from plugins.plugin_base import ZyronPlugin

class CustomMathPlugin(ZyronPlugin):
    @property
    def name(self) -> str:
        return "custom_math"

    @property
    def description(self) -> str:
        return "Provides basic custom calculations."

    def initialize(self) -> bool:
        # Load local assets or configurations
        return True

    def register_tools(self):
        @self.registry.register_tool(name="calculate_fibonacci", risk_level="LOW")
        def calculate_fibonacci(n: int) -> int:
            """
            Calculates the nth Fibonacci number.
            Args:
                n: target index
            """
            if n <= 0: return 0
            if n == 1: return 1
            a, b = 0, 1
            for _ in range(2, n + 1):
                a, b = b, a + b
            return b
```

---

## 🛡️ Coding Conventions & Security Policies

### 1. Destructive Command Isolation
**LLM security allowlist constraints**:
*   Never write functions that accept raw terminal input or shell commands (e.g. `execute_shell(command_string)`). Doing so exposes ZYRON to immediate LLM hijack/prompt injection threats.
*   Instead, expose named, parameterized routines (e.g. `shutdown_system()`, `delete_file(path)`).
*   Any function writing or modifying system settings must have its risk classified as `HIGH` to route through the safety confirmation popup.

### 2. Path Traversal Guard
Every file operation tool must resolve paths using `utils.security.validate_file_path` before triggering `open()`, `shutil`, or OS utilities.
```python
from utils.security import validate_file_path

def read_local_file(file_path: str) -> str:
    # Resolve physical link paths and assert target lies within Pictures or AppData
    safe_path = validate_file_path(file_path)
    with open(safe_path, 'r') as f:
        return f.read()
```

### 3. Error Handling Pattern
*   Do not let local tool execution crash the main thread. Return diagnostic strings or throw exceptions caught by the `ToolRegistry` handler.
*   Ollama connections must use the exponential retry loops built into the `ConversationEngine` process turns.
