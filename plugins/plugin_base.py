# ZYRON/plugins/plugin_base.py
from abc import ABC, abstractmethod
from typing import Dict, Any
from ai.tool_registry import ToolRegistry

class ZyronPlugin(ABC):
    """
    Abstract base class for all Zyron skills/plugins.
    Plugins inherit from this class to dynamically hook new tools
    into ZYRON's cognitive model interface at startup.
    """
    def __init__(self, tool_registry: ToolRegistry):
        self.registry = tool_registry

    @property
    @abstractmethod
    def name(self) -> str:
        """Returns plugin descriptor name."""
        pass

    @property
    @abstractmethod
    def description(self) -> str:
        """Returns brief text description of the plugin capability."""
        pass

    @abstractmethod
    def initialize(self) -> bool:
        """
        Runs internal initializations (e.g. downloading assets).
        Returns:
            bool: True if plugin initialization succeeds.
        """
        pass

    @abstractmethod
    def register_tools(self):
        """
        Uses self.registry.register_tool to register capabilities
        exposed to the LLM core.
        """
        pass
