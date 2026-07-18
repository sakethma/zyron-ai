# ZYRON/tests/test_tool_registry.py
import unittest
from ai.tool_registry import ToolRegistry
from utils.security import validate_file_path

class TestToolRegistry(unittest.TestCase):
    def setUp(self):
        self.registry = ToolRegistry()
        
        @self.registry.register_tool(name="mock_write_file", risk_level="HIGH")
        def mock_write_file(path: str, data: str):
            """Writes mock data."""
            safe_path = validate_file_path(path)
            return f"Wrote to {safe_path}"

    def test_malformed_tool_call_triggers_retry_not_crash(self):
        """Malformed XML strings or JSON syntax must output validation messages, not raise runtime crashes."""
        # 1. Invalid XML tags
        name, args, err = self.registry.parse_fallback_tool_call("just random speech with no tags")
        self.assertIsNone(name)
        self.assertIsNone(err)

        # 2. JSON decode syntax error
        name, args, err = self.registry.parse_fallback_tool_call("<tool_call>{invalid_json}</tool_call>")
        self.assertIsNone(name)
        self.assertIn("Invalid JSON", err)

        # 3. Missing name parameter
        name, args, err = self.registry.parse_fallback_tool_call("<tool_call>{\"arguments\": {}}</tool_call>")
        self.assertIsNone(name)
        self.assertIn("missing", err)

        # 4. Valid parse
        name, args, err = self.registry.parse_fallback_tool_call("<tool_call>{\"name\": \"mock_write_file\", \"arguments\": {\"path\": \"file.txt\"}}</tool_call>")
        self.assertEqual(name, "mock_write_file")
        self.assertIsNone(err)

    def test_path_traversal_blocked_in_file_tools(self):
        """File operations must reject path targets that attempt directory-traversal outside allowed workspaces."""
        # Allowed path
        valid_target = r"c:\Users\Administrator\Pictures\ZYRON\main.py"
        try:
            resolved = validate_file_path(valid_target)
            self.assertTrue(resolved)
        except PermissionError:
            self.fail("Security validator raised PermissionError on allowed root directory.")

        # Traversal payload
        traversal_target = r"c:\Users\Administrator\Pictures\..\Documents\passwords.txt"
        with self.assertRaises(PermissionError):
            validate_file_path(traversal_target)

if __name__ == "__main__":
    unittest.main()
