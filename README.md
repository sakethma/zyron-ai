# ZYRON: Offline-First AI Desktop Assistant

ZYRON is a fully local, offline-first AI desktop assistant for Windows. Designed with inspiration from Jarvis, it operates entirely on-device with zero reliance on cloud AI APIs, prioritizing user privacy, speed, and reliability.

---

## ⚙️ Hardware & Model Requirements

To run models locally without sluggishness, verify your RAM matches the recommended profiles:

| Module / Model | Min RAM | Recommended RAM | Latency Target (CPU) |
|---|---|---|---|
| **whisper-tiny-en** | 512 MB | 1 GB | < 200 ms |
| **whisper-base-en** | 1 GB | 2 GB | < 500 ms |
| **whisper-small-en** | 2 GB | 4 GB | < 1.5 s |
| **Gemma 3 4B / Qwen2.5 3B** | 8 GB | 16 GB | ~1.5 s reasoning |

---

## 🛡️ Windows Antivirus & Code-Signing Notice

> [!WARNING]
> Because ZYRON utilizes global mouse/keyboard simulation (`pyautogui`, `keyboard`) and native system controls, compiled executables generated via PyInstaller will likely be flagged by **Windows Defender** or smart screen filters on first run.

### Local Workarounds
For personal local use, you can bypass Windows Defender prompts:
1.  On launch, if prompted with Windows SmartScreen, click **More Info**.
2.  Select **Run anyway**.
3.  Alternatively, add the ZYRON installation directory to your **Windows Defender Exclusions list**.

### Production Distribution
If distributing ZYRON to other users, you must obtain a **Code Signing Certificate** (e.g., Sectigo or DigiCert) and sign the generated executables using the Windows SDK `signtool` utility:
```bash
signtool sign /tr http://timestamp.digicert.com /td sha256 /fd sha256 /a dist/ZYRON/ZYRON.exe
```

---

## 🚀 Quickstart & Setup

1.  Verify environment checks:
    ```bash
    python utils/installer_check.py
    ```
2.  Start Ollama:
    ```bash
    ollama run gemma3:4b
    ```
3.  Launch ZYRON:
    ```bash
    python main.py
    ```

For detailed architecture diagrams, developer plugins, and custom wake word models, view the files inside the [docs/](file:///c:/Users/Administrator/Pictures/ZYRON/docs/) directory.
