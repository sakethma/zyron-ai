# ZYRON/plugins/custom_plugin_example.py
from .plugin_base import ZyronPlugin
from ai.tool_registry import ToolRegistry

class CustomWeatherPlugin(ZyronPlugin):
    """
    An example ZYRON plugin providing local mock weather checks.
    """
    @property
    def name(self) -> str:
        return "weather_plugin"

    @property
    def description(self) -> str:
        return "Retrieves mock weather forecasts for local regions"

    def initialize(self) -> bool:
        # Load API configurations or keys if needed
        print("[WeatherPlugin] Successfully initialized.")
        return True

    def register_tools(self):
        # Register custom functions to the registry
        @self.registry.register_tool(name="get_current_weather", risk_level="LOW")
        def get_current_weather(location: str) -> str:
            """
            Retrieves current local weather conditions.
            Args:
                location: City or state target name (e.g. 'Seattle', 'New York')
            """
            # Implementation could query standard offline scraping or open weather maps
            return f"Mock weather for {location}: Sunny, 72°F."

        print("[WeatherPlugin] Registered tools with AI core registry.")
