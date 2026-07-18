# ZYRON User Guide

This guide helps you set up, customize, and troubleshoot ZYRON.

---

## 🛠️ Quickstart Walkthrough

1.  **Extract Distribution Files**: Open the compiled ZYRON folder.
2.  **Verify Host Dependencies**: Run the pre-flight check tool to print missing files/services:
    ```bash
    python utils/installer_check.py
    ```
3.  **Boot Ollama**: Download Ollama from https://ollama.com. Start the Ollama background service and download the default Gemma model:
    ```bash
    ollama run gemma3:4b
    ```
4.  **Install FFmpeg**: Make sure `ffmpeg` is added to your Windows system PATH (required for audio recording and Whisper transcriptions).
5.  **Run Assistant**: Execute the main boot loader script:
    ```bash
    python main.py
    ```

---

## 🗣️ Custom Wake Word Training

If you want ZYRON to wake up to a phrase other than "Hey Zyron", follow these steps to generate a custom openWakeWord `.onnx` model:

1.  **Gather Clips**: Record 100-300 audio segments of your custom phrase (16kHz WAV format, 1.5 seconds long).
2.  **Use Google Colab**: openWakeWord provides an automated training notebook using synthetic data augmentation. Open the [openWakeWord training notebook](https://colab.research.google.com/github/dscripka/openWakeWord/blob/main/notebooks/automatic_model_training.ipynb).
3.  **Generate Model**: Upload your audio clips, run the training cells, and download the resulting `my_custom_word.onnx` file.
4.  **Install Model**: Save the ONNX file into `ZYRON/models/wakeword/my_custom_word.onnx`.
5.  **Update Listener**: Modify `voice/wake_word.py` to point to the new model:
    `self.model = Model(wakeword_models=['models/wakeword/my_custom_word.onnx'])`

---

## 🔍 Troubleshooting Section

### 1. Ollama is Not Running / Model Not Found
*   **Error**: Dev console shows Ollama connection failures.
*   **Fix**: Check if Ollama is running in your Windows system tray. Try pinging the service:
    `curl http://localhost:11434`
    If it responds, verify the target model is pulled:
    `ollama pull gemma3:4b`

### 2. Missing FFmpeg
*   **Error**: STT Recorder fails to process WAV files.
*   **Fix**: Install FFmpeg using Windows Package Manager:
    `winget install --id Gyan.FFmpeg -e`
    Reopen your terminal/IDE for system PATH updates to take effect.

### 3. Microphone Permissions blocked
*   **Error**: AudioState transitions immediately to IDLE or fails to read microphone buffers.
*   **Fix**: Go to **Windows Settings ➔ Privacy & Security ➔ Microphone**. Make sure "Microphone access" and "Let desktop apps access your microphone" are toggled to **ON**.
