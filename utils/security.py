# ZYRON/utils/security.py
import os
from typing import List

DEFAULT_ALLOWLIST = [
    os.path.realpath(r"c:\Users\Administrator\Pictures"),
    os.path.realpath(r"C:\Users\Administrator\.gemini\antigravity-ide")
]

def validate_file_path(file_path: str, allowlisted_roots: List[str] = None) -> str:
    """
    Validates file path against directory-traversal exploits.
    Resolves real physical paths and asserts it falls within allowed roots.
    Returns:
        str: The fully resolved realpath.
    Raises:
        PermissionError: If path lies outside permitted directories.
    """
    if allowlisted_roots is None:
        allowlisted_roots = DEFAULT_ALLOWLIST
        
    resolved_path = os.path.realpath(file_path)
    
    # Check if the resolved path starts with any allowed root directory
    is_safe = False
    for root in allowlisted_roots:
        # Add trailing separator to prevent matching sibling directories
        root_with_sep = root if root.endswith(os.sep) else root + os.sep
        if resolved_path.startswith(root_with_sep) or resolved_path == root:
            is_safe = True
            break
            
    if not is_safe:
        raise PermissionError(
            f"Access Denied: Path '{file_path}' resolves to '{resolved_path}' "
            f"which lies outside permitted directories."
        )
        
    return resolved_path
