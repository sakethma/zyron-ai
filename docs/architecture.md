# ZYRON System Architecture & Data-Flow

This document describes the design diagrams, component boundaries, and internal scheduling rules of the ZYRON local AI assistant.

---

## 🏗️ System Architecture Diagram

```
ZYRON SYSTEM ARCHITECTURE
════════════════════════════════════════════════
UI LAYER (Qt Quick/QML — GPU composited)
├── Dashboard, Chat, Voice, Settings, Memory Viewer,
│   Plugin Manager, System Monitor, Developer Console
└── AnimationEngine (glow/pulse/ripple as QML shaders)

AUDIO PIPELINE (single owner of the mic device)
├── AudioDeviceManager   — arbitrates mic access between
│                          WakeWordListener / STTRecorder / TTSPlayback
├── WakeWordListener     — openWakeWord, paused during STT/TTS
├── STTEngine            — faster-whisper
└── TTSEngine            — Piper

AI CORE
├── ModelManager         — Ollama client, model swap/registry
├── ConversationEngine   — prompt assembly, tool-calling loop
└── ToolRegistry         — typed function-calling schema for all skills

SKILL MODULES (each a self-contained plugin)
├── SystemControl (volume/brightness/shutdown/lock)
├── AppLauncher (open/close/search Windows apps)
├── FileOps (search/read/path security)
├── VisionModule (face rec, QR, object detection)
├── BrowserAutomation (Playwright)
├── ProductivitySkills (notes, todo, reminders, calculator, calendar)
└── SystemMonitor (CPU/RAM/GPU/battery/net via psutil)

MEMORY LAYER
├── SQLite   — structured: conversations, tasks, notes, settings
└── ChromaDB — semantic: long-term memory, preferences, project context

SAFETY LAYER
└── ConfirmationGate — intercepts destructive actions before ToolRegistry executes them
════════════════════════════════════════════════
```

---

## 🎙️ Audio Contention & State Transitions

To prevent Windows microphone access errors, ZYRON uses a single-owner state machine:

```
[IDLE] ──➔ [LISTENING] ──➔ [RECORDING] ──➔ [THINKING] ──➔ [SPEAKING] ──➔ [IDLE]
```

*   **Exclusion Policy**: Microphone device locking is managed strictly by `AudioDeviceManager`. Only one of `WakeWordListener` or `STTEngine` can acquire the stream.
*   **Release Hand-off**: On wake word detection, `WakeWordListener` releases its mic hook completely *before* `AudioDeviceManager` validates transition to `RECORDING` state.
*   **Speech Playback**: During `SPEAKING`, mic input is locked to prevent capturing synthesized voice feedback as user queries.

---

## 🧠 Cognitive Retrieve & Safety Flows

```
  [User Input]
       │
       ▼
 [Memory Retrieval] ➔ (SQLite recent history + ChromaDB Weighted Semantic Context)
       │
       ▼
 [LLM Generation]
       │
       ├──[Tool Call Detected?] ➔ No ➔ [Stream Response to UI] ➔ [Persist Message]
       │
       ▼ Yes
 [Confirmation Gate]
       │
       ├──[Risk Level check]
       │     ├── LOW ➔ [Execute immediately] ➔ [Feed result back]
       │     └── HIGH ➔ [Pause Thread] ➔ [Emit QML Confirm Overlay]
       │                                       │
       │                    ┌──────────────────┴──────────────────┐
       │                    ▼ Approved                            ▼ Denied / 30s Timeout
       └──────────────➔ [Run Tool]                          [Cancel Tool]
                            │                                     │
                            ▼                                     ▼
                     [Inject Output]                       [Inject Cancel Warning]
```
