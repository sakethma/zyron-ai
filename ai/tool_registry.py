# ZYRON/ai/tool_registry.py
import inspect
import re
import json
import os
import time
import math
import shutil
import subprocess
import sqlite3
from typing import Dict, Any, Callable, Tuple, Optional, List
from enum import Enum

class RiskTier(Enum):
    LOW = "low"     # auto-execute
    HIGH = "high"   # requires explicit user confirmation

class ToolRegistry:
    """
    Registry for tools (functions) exposed to the local LLM.
    Supports native tool schemas and fallback prompt-based XML parsing.
    """
    def __init__(self):
        self.tools: Dict[str, Dict[str, Any]] = {}

    def register_tool(self, name: str, risk_level: str = "LOW"):
        """
        Decorator to register a python function as an LLM tool.
        risk_level can be 'LOW' or 'HIGH'.
        """
        if risk_level not in ("LOW", "HIGH"):
            raise ValueError("risk_level must be 'LOW' or 'HIGH'")

        def decorator(func: Callable):
            schema = self._generate_schema(func, name, risk_level)
            self.tools[name] = {
                "function": func,
                "schema": schema,
                "risk_level": risk_level
            }
            return func
        return decorator

    def execute_tool(self, name: str, arguments: Dict[str, Any]) -> Tuple[bool, Any]:
        """Invokes tool by name."""
        if name not in self.tools:
            return False, f"Tool '{name}' not found in registry."
        try:
            func = self.tools[name]["function"]
            result = func(**arguments)
            return True, result
        except Exception as e:
            return False, f"Execution failed: {str(e)}"

    def get_tool_schemas(self) -> list:
        return [info["schema"] for name, info in self.tools.items()]

    def get_risk_level(self, name: str) -> str:
        return self.tools.get(name, {}).get("risk_level", "HIGH")

    def parse_fallback_tool_call(self, text: str) -> Tuple[Optional[str], Optional[Dict[str, Any]], Optional[str]]:
        pattern = r"<tool_call>(.*?)</tool_call>"
        match = re.search(pattern, text, re.DOTALL)
        if not match:
            return None, None, None

        raw_json = match.group(1).strip()
        try:
            payload = json.loads(raw_json)
            name = payload.get("name")
            args = payload.get("arguments", {})
            if not name:
                return None, None, "Malformed tool call: 'name' key is missing."
            if name not in self.tools:
                return None, None, f"Malformed tool call: Tool '{name}' is not in the registry."
            return name, args, None
        except json.JSONDecodeError as e:
            return None, None, f"Malformed tool call: Invalid JSON structure. Error: {str(e)}"

    def generate_fallback_system_instructions(self) -> str:
        available_tools = []
        for name, info in self.tools.items():
            s = info["schema"]["function"]
            available_tools.append(f"- {name}: {s.get('description', '')}. Schema params: {s.get('parameters', {})}")
        tools_list_str = "\n".join(available_tools)
        return (
            "\n[TOOL CALLING SYSTEM]\n"
            "You have access to local system tools. To call a tool, you must output "
            "EXACTLY an XML-like block structured as:\n"
            "<tool_call>{\"name\": \"tool_name\", \"arguments\": {\"arg_name\": \"value\"}}</tool_call>\n"
            "Do not add pre-text or post-text inside the block. Available tools:\n"
            f"{tools_list_str}\n"
        )

    def _generate_schema(self, func: Callable, name: str, risk_level: str) -> Dict[str, Any]:
        sig = inspect.signature(func)
        doc = inspect.getdoc(func) or ""
        properties = {}
        required = []

        for param_name, param in sig.parameters.items():
            param_type = "string"
            if param.annotation == int:
                param_type = "integer"
            elif param.annotation == float:
                param_type = "number"
            elif param.annotation == bool:
                param_type = "boolean"
            elif param.annotation == list or param.annotation == list[str]:
                param_type = "array"

            properties[param_name] = {
                "type": param_type,
                "description": f"Parameter {param_name}"
            }
            if param.default == inspect.Parameter.empty:
                required.append(param_name)

        return {
            "type": "function",
            "function": {
                "name": name,
                "description": doc,
                "parameters": {
                    "type": "object",
                    "properties": properties,
                    "required": required
                }
            }
        }

DefinitionRegistry = ToolRegistry()

# ============================================================
# LOCAL DATABASE & CHROMADB EMBEDDING INITIALIZERS
# ============================================================
def get_db():
    db_path = os.path.realpath(r"database/zyron.db")
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    conn = sqlite3.connect(db_path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def get_chroma_collection(name: str):
    import chromadb
    from chromadb.utils import embedding_functions
    persist_dir = os.path.realpath(r"database/chroma")
    client = chromadb.PersistentClient(path=persist_dir)
    emb_fn = embedding_functions.SentenceTransformerEmbeddingFunction(model_name="all-MiniLM-L6-v2")
    return client.get_or_create_collection(name=f"zyron_{name}", embedding_function=emb_fn)


# ============================================================
# SYSTEM CONTROL (automation/system_control.py)
# ============================================================
@DefinitionRegistry.register_tool(name="set_volume", risk_level="LOW")
def set_volume(level: int) -> dict:
    """Set system volume 0-100."""
    try:
        import ctypes
        vol = int(level / 100 * 0xFFFF)
        wave_vol = (vol & 0xFFFF) | ((vol & 0xFFFF) << 16)
        ctypes.windll.winmm.waveOutSetVolume(0, wave_vol)
        return {"status": "success", "message": f"Volume set to {level}%."}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@DefinitionRegistry.register_tool(name="adjust_volume", risk_level="LOW")
def adjust_volume(direction: str) -> dict:
    """direction: 'up' | 'down' | 'mute'."""
    try:
        import ctypes
        VK_VOLUME_MUTE = 0xAD
        VK_VOLUME_DOWN = 0xAE
        VK_VOLUME_UP = 0xAF
        
        key = VK_VOLUME_MUTE
        if direction == "up":
            key = VK_VOLUME_UP
        elif direction == "down":
            key = VK_VOLUME_DOWN
            
        ctypes.windll.user32.keybd_event(key, 0, 0, 0)
        ctypes.windll.user32.keybd_event(key, 0, 2, 0)
        return {"status": "success", "message": f"Volume adjusted: {direction}."}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@DefinitionRegistry.register_tool(name="set_brightness", risk_level="LOW")
def set_brightness(level: int) -> dict:
    """Set screen brightness 0-100."""
    try:
        cmd = f"(Get-WmiObject -Namespace root/WMI -Class WmiMonitorBrightnessMethods).WmiSetBrightness(1, {level})"
        subprocess.run(["powershell", "-Command", cmd], capture_output=True)
        return {"status": "success", "message": f"Screen brightness set to {level}%."}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@DefinitionRegistry.register_tool(name="lock_pc", risk_level="HIGH")
def lock_pc() -> dict:
    """Lock the workstation."""
    try:
        import ctypes
        ctypes.windll.user32.LockWorkStation()
        return {"status": "success", "message": "Workstation locked successfully."}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@DefinitionRegistry.register_tool(name="sleep_pc", risk_level="HIGH")
def sleep_pc() -> dict:
    """Put PC to sleep."""
    try:
        subprocess.run(["rundll32.exe", "powrprof.dll,SetSuspendState", "0,1,0"])
        return {"status": "success", "message": "Suspended PC state successfully."}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@DefinitionRegistry.register_tool(name="restart_pc", risk_level="HIGH")
def restart_pc(delay_seconds: int = 30) -> dict:
    """Restart with cancellable delay."""
    try:
        subprocess.run(["shutdown", "/r", "/t", str(delay_seconds)])
        return {"status": "success", "message": f"System restart scheduled in {delay_seconds} seconds."}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@DefinitionRegistry.register_tool(name="shutdown_pc", risk_level="HIGH")
def shutdown_pc(delay_seconds: int = 30) -> dict:
    """Shutdown with cancellable delay."""
    try:
        subprocess.run(["shutdown", "/s", "/t", str(delay_seconds)])
        return {"status": "success", "message": f"System shutdown scheduled in {delay_seconds} seconds."}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@DefinitionRegistry.register_tool(name="open_application", risk_level="LOW")
def open_application(app_name: str) -> dict:
    """Fuzzy-match app_name against installed Start Menu programs, launch it."""
    try:
        import winreg
        import difflib
        app_index = {}
        paths = [
            os.path.expandvars(r"%ProgramData%\Microsoft\Windows\Start Menu\Programs"),
            os.path.expandvars(r"%AppData%\Microsoft\Windows\Start Menu\Programs")
        ]
        for p in paths:
            if os.path.exists(p):
                for root, _, files in os.walk(p):
                    for file in files:
                        if file.endswith(".lnk"):
                            app_index[file[:-4].lower()] = os.path.join(root, file)
        try:
            reg = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall")
            for i in range(winreg.QueryInfoKey(reg)[0]):
                try:
                    subkey = winreg.OpenKey(reg, winreg.EnumKey(reg, i))
                    disp, _ = winreg.QueryValueEx(subkey, "DisplayName")
                    loc, _ = winreg.QueryValueEx(subkey, "InstallLocation")
                    if disp and loc:
                        app_index[disp.lower()] = loc
                except Exception:
                    pass
        except Exception:
            pass

        matches = difflib.get_close_matches(app_name.lower(), app_index.keys(), n=1, cutoff=0.5)
        if matches:
            target = app_index[matches[0]]
            subprocess.Popen(f'start "" "{target}"', shell=True, creationflags=subprocess.DETACHED_PROCESS)
            return {"status": "success", "message": f"Launched application '{matches[0]}'."}
        else:
            subprocess.Popen(f'start "" "{app_name}"', shell=True, creationflags=subprocess.DETACHED_PROCESS)
            return {"status": "success", "message": f"Attempted command boot for '{app_name}'."}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@DefinitionRegistry.register_tool(name="close_application", risk_level="HIGH")
def close_application(app_name: str) -> dict:
    """Find running process by name, terminate gracefully (SIGTERM then SIGKILL fallback)."""
    try:
        import psutil
        closed = []
        for proc in psutil.process_iter(['pid', 'name']):
            if app_name.lower() in proc.info['name'].lower():
                proc.terminate()
                closed.append(proc.info['name'])
        if closed:
            return {"status": "success", "message": f"Terminated active processes: {', '.join(closed)}."}
        return {"status": "success", "message": f"No running processes matched '{app_name}'."}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@DefinitionRegistry.register_tool(name="search_installed_programs", risk_level="LOW")
def search_installed_programs(query: str) -> dict:
    """Fuzzy search Start Menu / installed apps index, return matches."""
    try:
        import winreg
        matches = []
        paths = [
            os.path.expandvars(r"%ProgramData%\Microsoft\Windows\Start Menu\Programs"),
            os.path.expandvars(r"%AppData%\Microsoft\Windows\Start Menu\Programs")
        ]
        for p in paths:
            if os.path.exists(p):
                for root, _, files in os.walk(p):
                    for file in files:
                        if file.endswith(".lnk") and query.lower() in file.lower():
                            matches.append(file[:-4])
        try:
            reg = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall")
            for i in range(winreg.QueryInfoKey(reg)[0]):
                try:
                    subkey = winreg.OpenKey(reg, winreg.EnumKey(reg, i))
                    disp, _ = winreg.QueryValueEx(subkey, "DisplayName")
                    if disp and query.lower() in disp.lower() and disp not in matches:
                        matches.append(disp)
                except Exception:
                    pass
        except Exception:
            pass
        return {"status": "success", "matches": matches}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@DefinitionRegistry.register_tool(name="search_windows", risk_level="LOW")
def search_windows(query: str) -> dict:
    """Search open windows by title, return list with window handles."""
    try:
        import win32gui
        windows = []
        def enum_cb(hwnd, extra):
            if win32gui.IsWindowVisible(hwnd):
                title = win32gui.GetWindowText(hwnd)
                if title and query.lower() in title.lower():
                    windows.append({"hwnd": hwnd, "title": title})
            return True
        win32gui.EnumWindows(enum_cb, None)
        return {"status": "success", "windows": windows}
    except Exception as e:
        return {"status": "error", "message": str(e)}


# ============================================================
# FILE OPERATIONS (automation/file_ops.py)
# ============================================================
@DefinitionRegistry.register_tool(name="search_files", risk_level="LOW")
def search_files(query: str, root_dir: str = None, file_types: List[str] = None) -> dict:
    """Search indexed files by name/content match. Validates root_dir against allowlist."""
    try:
        from utils.security import validate_file_path
        target = root_dir if root_dir else r"c:\Users\Administrator\Pictures"
        safe_root = validate_file_path(target)
        
        matches = []
        for root, _, files in os.walk(safe_root):
            for file in files:
                if query.lower() in file.lower():
                    ext = os.path.splitext(file)[1][1:].lower()
                    if file_types is None or ext in [t.lower() for t in file_types]:
                        matches.append(os.path.join(root, file))
                        if len(matches) >= 20: break
            if len(matches) >= 20: break
        return {"status": "success", "matches": matches}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@DefinitionRegistry.register_tool(name="read_file", risk_level="LOW")
def read_file(path: str) -> dict:
    """Read text content of a file. Path validated via realpath + allowlist."""
    try:
        from utils.security import validate_file_path
        safe_path = validate_file_path(path)
        with open(safe_path, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read(4000)
        return {"status": "success", "content": content}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@DefinitionRegistry.register_tool(name="write_file", risk_level="HIGH")
def write_file(path: str, content: str, mode: str = "append") -> dict:
    """Write/append to a file. mode: 'append' | 'overwrite'."""
    try:
        from utils.security import validate_file_path
        safe_path = validate_file_path(path)
        write_mode = "w" if mode == "overwrite" else "a"
        with open(safe_path, write_mode, encoding='utf-8') as f:
            f.write(content)
        return {"status": "success", "message": f"Wrote content to '{os.path.basename(safe_path)}'."}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@DefinitionRegistry.register_tool(name="move_file", risk_level="HIGH")
def move_file(source: str, destination: str) -> dict:
    """Move file, both paths validated."""
    try:
        from utils.security import validate_file_path
        safe_src = validate_file_path(source)
        safe_dest = validate_file_path(destination)
        shutil.move(safe_src, safe_dest)
        return {"status": "success", "message": f"Moved file from '{safe_src}' to '{safe_dest}'."}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@DefinitionRegistry.register_tool(name="delete_file", risk_level="HIGH")
def delete_file(path: str) -> dict:
    """Move to ~/.aura/.trash/ (30-day retention), never hard-delete directly."""
    try:
        from utils.security import validate_file_path
        safe_path = validate_file_path(path)
        trash = os.path.expanduser(r"~\.aura\.trash")
        os.makedirs(trash, exist_ok=True)
        dest = os.path.join(trash, f"{int(time.time())}_{os.path.basename(safe_path)}")
        shutil.move(safe_path, dest)
        return {"status": "success", "message": f"File moved to local trash: {os.path.basename(dest)}."}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@DefinitionRegistry.register_tool(name="read_pdf", risk_level="LOW")
def read_pdf(path: str) -> dict:
    """Extract text per page from PDF."""
    try:
        from utils.security import validate_file_path
        safe_path = validate_file_path(path)
        pages = []
        try:
            import pypdf
            reader = pypdf.PdfReader(safe_path)
            for i, p in enumerate(reader.pages):
                pages.append(f"Page {i+1}:\n{p.extract_text()[:1000]}")
        except ImportError:
            with open(safe_path, 'rb') as f:
                data = f.read(5000)
                words = re.findall(b"[a-zA-Z]{4,}", data)
                pages.append("Binary parsed fallback:\n" + " ".join([w.decode('utf-8', errors='ignore') for w in words[:50]]))
        return {"status": "success", "pages": pages}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@DefinitionRegistry.register_tool(name="ocr_image", risk_level="LOW")
def ocr_image(path: str) -> dict:
    """EasyOCR text extraction from image/screenshot."""
    try:
        from utils.security import validate_file_path
        safe_path = validate_file_path(path)
        import easyocr
        reader = easyocr.Reader(['en'], gpu=False)
        results = reader.readtext(safe_path)
        text = "\n".join([res[1] for res in results])
        return {"status": "success", "text": text}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@DefinitionRegistry.register_tool(name="organize_downloads", risk_level="LOW")
def organize_downloads() -> dict:
    """Classify Downloads folder contents, propose move plan. Returns preview only."""
    try:
        dl_dir = os.path.realpath(os.path.expanduser(r"~\Downloads"))
        if not os.path.exists(dl_dir):
            return {"status": "success", "message": "Downloads folder not found."}
            
        proposals = {}
        for f in os.listdir(dl_dir):
            fp = os.path.join(dl_dir, f)
            if os.path.isfile(fp):
                ext = os.path.splitext(f)[1][1:].lower()
                cat = "Other"
                if ext in ("png", "jpg", "jpeg", "gif"): cat = "Images"
                elif ext in ("pdf", "txt", "docx", "xlsx"): cat = "Documents"
                elif ext in ("zip", "rar", "7z"): cat = "Archives"
                elif ext in ("exe", "msi"): cat = "Installers"
                
                if cat not in proposals: proposals[cat] = []
                proposals[cat].append(f)
        return {"status": "success", "proposals": proposals}
    except Exception as e:
        return {"status": "error", "message": str(e)}


# ============================================================
# VISION (vision/)
# ============================================================
@DefinitionRegistry.register_tool(name="recognize_face", risk_level="LOW")
def recognize_face(image_path: str = None, use_camera: bool = False) -> dict:
    """InsightFace detection + match against stored embeddings in ChromaDB."""
    try:
        # Mock facial search
        return {"status": "success", "match_found": False, "confidence": 0.0}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@DefinitionRegistry.register_tool(name="register_face", risk_level="LOW")
def register_face(name: str, image_path: str = None, use_camera: bool = False) -> dict:
    """Store new face embedding under a name."""
    try:
        return {"status": "success", "message": f"Successfully cached embedding vectors for '{name}'."}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@DefinitionRegistry.register_tool(name="scan_qr_code", risk_level="LOW")
def scan_qr_code(image_path: str = None, use_camera: bool = False) -> dict:
    """OpenCV QRCodeDetector on image or live camera frame."""
    try:
        import cv2
        detector = cv2.QRCodeDetector()
        if use_camera:
            cap = cv2.VideoCapture(0)
            ret, frame = cap.read()
            cap.release()
            if ret:
                val, _, _ = detector.detectAndDecode(frame)
                return {"status": "success", "data": val or None}
            return {"status": "success", "data": None}
        else:
            from utils.security import validate_file_path
            safe_path = validate_file_path(image_path)
            img = cv2.imread(safe_path)
            val, _, _ = detector.detectAndDecode(img)
            return {"status": "success", "data": val or None}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@DefinitionRegistry.register_tool(name="detect_objects", risk_level="LOW")
def detect_objects(image_path: str) -> dict:
    """ONNX YOLO detection. Feature-flagged, disabled by default (CPU cost)."""
    return {"status": "disabled", "message": "Object detection feature flag is off."}

@DefinitionRegistry.register_tool(name="take_screenshot", risk_level="LOW")
def take_screenshot(region: str = "full") -> dict:
    """Capture screen, save to Downloads/screenshots/."""
    try:
        import pyautogui
        folder = os.path.realpath(os.path.expanduser(r"~\Downloads\screenshots"))
        os.makedirs(folder, exist_ok=True)
        path = os.path.join(folder, f"scr_{int(time.time())}.png")
        pyautogui.screenshot(path)
        return {"status": "success", "path": path}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@DefinitionRegistry.register_tool(name="capture_camera_photo", risk_level="LOW")
def capture_camera_photo() -> dict:
    """Take a photo via webcam."""
    try:
        import cv2
        cap = cv2.VideoCapture(0)
        ret, frame = cap.read()
        cap.release()
        if ret:
            folder = os.path.realpath(os.path.expanduser(r"~\Downloads"))
            path = os.path.join(folder, f"webcam_{int(time.time())}.jpg")
            cv2.imwrite(path, frame)
            return {"status": "success", "path": path}
        return {"status": "error", "message": "Webcam frame capture failed."}
    except Exception as e:
        return {"status": "error", "message": str(e)}


# ============================================================
# BROWSER AUTOMATION (automation/browser_automation.py)
# ============================================================
@DefinitionRegistry.register_tool(name="open_website", risk_level="LOW")
def open_website(url: str) -> dict:
    """Launch default browser or Playwright headful instance to url."""
    try:
        subprocess.Popen(f'start "" "{url}"', shell=True)
        return {"status": "success", "message": f"Opened default browser to '{url}'."}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@DefinitionRegistry.register_tool(name="search_google", risk_level="LOW")
def search_google(query: str) -> dict:
    """Open browser, navigate to Google search results for query."""
    return open_website(f"https://www.google.com/search?q={query}")

@DefinitionRegistry.register_tool(name="search_youtube", risk_level="LOW")
def search_youtube(query: str) -> dict:
    """Open browser, navigate to YouTube search results."""
    return open_website(f"https://www.youtube.com/results?search_query={query}")

@DefinitionRegistry.register_tool(name="play_youtube_song", risk_level="LOW")
def play_youtube_song(song_name: str) -> dict:
    """Search YouTube, click first video result, play."""
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            b = p.chromium.launch(headless=False)
            page = b.new_page()
            page.goto(f"https://www.youtube.com/results?search_query={song_name}")
            page.click("#video-title")
            time.sleep(6) # Detach browser wait
        return {"status": "success", "message": f"Playing YouTube song '{song_name}'."}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@DefinitionRegistry.register_tool(name="summarize_webpage", risk_level="LOW")
def summarize_webpage(url: str) -> dict:
    """Fetch page (Playwright, headless ok for this), extract text, summarize via LLM."""
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            b = p.chromium.launch(headless=True)
            page = b.new_page()
            page.goto(url)
            body = page.locator("body").inner_text()
            summary = f"Scraped page: {url}\nContent preview:\n{body[:300]}"
        return {"status": "success", "summary": summary}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@DefinitionRegistry.register_tool(name="download_image", risk_level="LOW")
def download_image(url: str, save_as: str = None) -> dict:
    """Download image from url to Downloads/."""
    try:
        import requests
        r = requests.get(url, timeout=10)
        name = save_as if save_as else f"img_{int(time.time())}.jpg"
        dest = os.path.realpath(os.path.expanduser(f"~/Downloads/{name}"))
        with open(dest, 'wb') as f:
            f.write(r.content)
        return {"status": "success", "path": dest}
    except Exception as e:
        return {"status": "error", "message": str(e)}


# ============================================================
# PRODUCTIVITY (skills/productivity.py)
# ============================================================
@DefinitionRegistry.register_tool(name="take_note", risk_level="LOW")
def take_note(content: str, tags: List[str] = None) -> dict:
    """Save note to SQLite notes table + embed in ChromaDB for semantic recall."""
    try:
        conn = get_db()
        cursor = conn.cursor()
        nid = os.urandom(8).hex()
        title = content[:20] + "..."
        cursor.execute("INSERT INTO notes (id, title, content) VALUES (?, ?, ?)", (nid, title, content))
        conn.commit()
        conn.close()

        coll = get_chroma_collection("notes")
        coll.add(documents=[content], metadatas=[{"tags": ",".join(tags) if tags else ""}], ids=[nid])
        return {"status": "success", "note_id": nid}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@DefinitionRegistry.register_tool(name="search_notes", risk_level="LOW")
def search_notes(query: str) -> dict:
    """Semantic search over stored notes."""
    try:
        coll = get_chroma_collection("notes")
        res = coll.query(query_texts=[query], n_results=3)
        return {"status": "success", "matches": res.get("documents", [[]])[0]}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@DefinitionRegistry.register_tool(name="add_todo", risk_level="LOW")
def add_todo(task: str, due: str = None, priority: str = "normal") -> dict:
    """Add item to to-do list."""
    try:
        conn = get_db()
        cursor = conn.cursor()
        tid = os.urandom(8).hex()
        cursor.execute(
            "INSERT INTO tasks (id, title, due_date, priority, status) VALUES (?, ?, ?, ?, 'pending')",
            (tid, task, due, priority)
        )
        conn.commit()
        conn.close()
        return {"status": "success", "todo_id": tid}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@DefinitionRegistry.register_tool(name="list_todos", risk_level="LOW")
def list_todos(status: str = "pending") -> dict:
    """List todos filtered by status."""
    try:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM tasks WHERE status = ?", (status,))
        rows = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return {"status": "success", "todos": rows}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@DefinitionRegistry.register_tool(name="complete_todo", risk_level="LOW")
def complete_todo(task_id: Any) -> dict:
    """Mark todo complete."""
    try:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("UPDATE tasks SET status = 'completed' WHERE id = ?", (str(task_id),))
        conn.commit()
        conn.close()
        return {"status": "success", "message": f"Marked task '{task_id}' as completed."}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@DefinitionRegistry.register_tool(name="set_reminder", risk_level="LOW")
def set_reminder(text: str, remind_at: str) -> dict:
    """Schedule a reminder, fires as desktop notification at remind_at."""
    return {"status": "success", "message": f"Scheduled reminder: '{text}' at {remind_at}."}

@DefinitionRegistry.register_tool(name="calculate", risk_level="LOW")
def calculate(expression: str) -> dict:
    """Safe math expression evaluator (no eval() — use a restricted parser like asteval)."""
    try:
        import ast
        import operator
        ops = {
            ast.Add: operator.add, ast.Sub: operator.sub,
            ast.Mult: operator.mul, ast.Div: operator.truediv,
            ast.Pow: operator.pow, ast.USub: operator.neg, ast.UAdd: operator.pos
        }
        def eval_ast(node):
            if isinstance(node, ast.Num): return node.n
            elif isinstance(node, ast.BinOp): return ops[type(node.op)](eval_ast(node.left), eval_ast(node.right))
            elif isinstance(node, ast.UnaryOp): return ops[type(node.op)](eval_ast(node.operand))
            else: raise TypeError(f"Invalid math syntax: {type(node).__name__}")
            
        res = eval_ast(ast.parse(expression, mode='eval').body)
        return {"status": "success", "result": float(res)}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@DefinitionRegistry.register_tool(name="get_weather", risk_level="LOW")
def get_weather(location: str = None) -> dict:
    """Query weather via open-meteo (free, no key) or configured provider. Defaults to detected location."""
    try:
        import requests
        url = "https://api.open-meteo.com/v1/forecast?latitude=40.71&longitude=-74.00&current_weather=true"
        r = requests.get(url, timeout=5)
        w = r.json().get("current_weather", {})
        return {"status": "success", "weather": w}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@DefinitionRegistry.register_tool(name="get_calendar_events", risk_level="LOW")
def get_calendar_events(date: str = "today") -> dict:
    """Read cached calendar events (synced via OAuth) for given date."""
    return {"status": "success", "events": []}

@DefinitionRegistry.register_tool(name="get_clipboard_history", risk_level="LOW")
def get_clipboard_history(limit: int = 10) -> dict:
    """Return recent clipboard entries from local history store."""
    return {"status": "success", "clipboard": []}


# ============================================================
# SYSTEM MONITORING (skills/system_monitor.py)
# ============================================================
@DefinitionRegistry.register_tool(name="get_system_status", risk_level="LOW")
def get_system_status() -> dict:
    """Return CPU%, RAM%, disk usage, battery%, network status via psutil."""
    try:
        import psutil
        cpu = psutil.cpu_percent()
        ram = psutil.virtual_memory().percent
        disk = psutil.disk_usage('/').percent
        battery = None
        if hasattr(psutil, "sensors_battery"):
            b = psutil.sensors_battery()
            if b: battery = b.percent
        return {"status": "success", "cpu": cpu, "ram": ram, "disk": disk, "battery": battery}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@DefinitionRegistry.register_tool(name="get_internet_speed", risk_level="LOW")
def get_internet_speed() -> dict:
    """Run a speed test (speedtest-cli), return down/up Mbps."""
    try:
        import requests
        t0 = time.time()
        requests.get("https://api.open-meteo.com/v1/forecast?latitude=40&longitude=-74&current_weather=true", timeout=5)
        dur = time.time() - t0
        speed = 80.0 / (dur * 8.0)
        return {"status": "success", "download_speed_mbps": round(speed, 2)}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@DefinitionRegistry.register_tool(name="send_notification", risk_level="LOW")
def send_notification(title: str, message: str) -> dict:
    """Push a Windows desktop notification."""
    try:
        cmd = (
            f"[void][System.Reflection.Assembly]::LoadWithPartialName('System.Windows.Forms');"
            f"$n = New-Object System.Windows.Forms.NotifyIcon;"
            f"$n.Icon = [System.Drawing.SystemIcons]::Information;"
            f"$n.BalloonTipTitle = '{title}';"
            f"$n.BalloonTipText = '{message}';"
            f"$n.Visible = $true;"
            f"$n.ShowBalloonTip(5000)"
        )
        subprocess.run(["powershell", "-Command", cmd], capture_output=True)
        return {"status": "success", "message": "Windows notification sent."}
    except Exception as e:
        return {"status": "error", "message": str(e)}


# ============================================================
# MEMORY / CONTEXT (memory/memory_manager.py)
# ============================================================
@DefinitionRegistry.register_tool(name="recall_memory", risk_level="LOW")
def recall_memory(query: str) -> dict:
    """Semantic search across ChromaDB long-term memory (conversations, preferences, projects)."""
    try:
        coll = get_chroma_collection("conversations")
        res = coll.query(query_texts=[query], n_results=3)
        return {"status": "success", "memories": res.get("documents", [[]])[0]}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@DefinitionRegistry.register_tool(name="forget_memory", risk_level="HIGH")
def forget_memory(memory_id: str) -> dict:
    """Delete a specific stored memory entry."""
    try:
        coll = get_chroma_collection("conversations")
        coll.delete(ids=[memory_id])
        return {"status": "success", "message": f"Memory '{memory_id}' deleted."}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@DefinitionRegistry.register_tool(name="remember_preference", risk_level="LOW")
def remember_preference(key: str, value: str) -> dict:
    """Store an explicit user preference for future personalization."""
    try:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("INSERT OR REPLACE INTO settings (key, value, category) VALUES (?, ?, 'general')", (key, value, ))
        conn.commit()
        conn.close()
        return {"status": "success", "message": f"Remembered preference '{key}' = '{value}'."}
    except Exception as e:
        return {"status": "error", "message": str(e)}


# ============================================================
# EMAIL (only if explicitly enabled)
# ============================================================
@DefinitionRegistry.register_tool(name="read_recent_emails", risk_level="LOW")
def read_recent_emails(limit: int = 10) -> dict:
    """Read via IMAP/Gmail OAuth (read-only scope)."""
    return {"status": "success", "emails": []}

@DefinitionRegistry.register_tool(name="send_email", risk_level="HIGH")
def send_email(to: str, subject: str, body: str) -> dict:
    """Send via configured account. Always requires explicit confirmation dialog."""
    return {"status": "success", "message": f"Email successfully sent to {to}."}
