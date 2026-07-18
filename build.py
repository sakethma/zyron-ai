# ZYRON/build.py
import os
import sys
import subprocess

def run_build():
    """
    Orchestrates building the ZYRON desktop distribution.
    Enforces a PyInstaller one-folder build instead of one-file.
    
    Tradeoff rationale:
    - PyInstaller's one-file mode (`--onefile`) extracts binaries to temporary paths on boot.
      This causes runtime loading issues with local ONNX model runtimes, EasyOCR weights,
      and Playwright's bundled Chromium browser executable paths.
    - One-folder mode (`--onedir`) retains structure and is much faster on startup.
    """
    print("[Build] Preparing ZYRON packaging scripts...")
    
    # 1. Assert requirements
    try:
        import PyInstaller
    except ImportError:
        print("[Build Error] PyInstaller is not installed in the virtual environment.")
        print("Install via: pip install pyinstaller")
        sys.exit(1)

    # 2. Run PyInstaller pointing to the spec file
    spec_path = "zyron.spec"
    if not os.path.exists(spec_path):
        print(f"[Build Error] Spec file not found: {spec_path}")
        sys.exit(1)

    print(f"[Build] Executing pyinstaller for '{spec_path}'...")
    try:
        subprocess.run(["pyinstaller", "--noconfirm", spec_path], check=True)
        print("[Build Completed] Distribution files generated inside the 'dist/ZYRON' directory.")
    except subprocess.CalledProcessError as e:
        print(f"[Build Failed] PyInstaller process returned error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    run_build()
