<!-- Professional project documentation for Veera AI -->

<div align="center">
  <img src="assets/veera_logo.png" alt="Veera AI logo" width="120" />
  <h1>Veera AI — Personal Windows Desktop Assistant</h1>
  <p><strong>Your voice-controlled desktop companion for productivity, PC automation and everyday information.</strong></p>
  <p>
    <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python" />
    <img src="https://img.shields.io/badge/Platform-Windows-0078D6?style=for-the-badge&logo=windows&logoColor=white" alt="Windows" />
    <img src="https://img.shields.io/badge/Interface-CustomTkinter-1f6feb?style=for-the-badge" alt="CustomTkinter" />
  </p>
  <p>
    <a href="#-features">Features</a> ·
    <a href="#-installation">Installation</a> ·
    <a href="#-usage">Usage</a> ·
    <a href="#-configuration">Configuration</a>
  </p>
</div>

---

## Overview

**Veera AI** is a modular, voice-enabled Windows desktop assistant. It combines speech recognition, text-to-speech, configurable AI reasoning providers, natural-language command routing, PC automation, screen analysis, web research and productivity tools in one application.

You can use Veera from a command-line voice session or launch its CustomTkinter graphical dashboard. The assistant supports the wake phrases **"Hey Veera"** and **"Hey Friday"**, and understands a range of English and Roman Urdu commands.

The project also includes a plugin system for reusable routines, persistent conversation/fact memory, a background system monitor, and an Inno Setup script for packaging a Windows installer.

## Features

### 🎙️ Voice interaction

- Wake-word standby loop with "Hey Veera" and "Hey Friday" phrases.
- Speech-to-text using the SpeechRecognition Google recognizer integration.
- Neural speech synthesis using Edge-TTS, with local pyttsx3/SAPI fallback.
- Configurable voice, speech rate and TTS engine.
- English and Urdu/Pakistani English recognition paths.
- Text command handling through the desktop dashboard and CLI session.

### 🧠 AI reasoning

- Provider routing for Google Gemini, Groq Cloud and local Ollama.
- Automatic provider strategy with configurable provider selection.
- API key and AI settings management through the application configuration dialog.
- Short, speech-friendly assistant responses.
- Wikipedia summary lookup as a lightweight knowledge fallback.

**Provider availability depends on your own API credentials, network access and/or a locally running Ollama service.** No API keys are included in this repository.

### 🖥️ Desktop and PC automation

- Launch and close common desktop applications.
- Open frequently used folders and websites.
- Control system volume and screen brightness.
- Read battery, CPU, memory and system information.
- Capture screenshots.
- Lock, sleep, restart and shutdown workflows with confirmation safeguards.
- Organize files in the Downloads folder.
- Run PC cleanup/optimization and system diagnostics workflows.
- Check network connectivity and speed.
- Create project folder structures and run supported PC workflows.

Some commands are Windows-specific and may require appropriate permissions or installed applications.

### 👁️ Screen and vision intelligence

- Analyze the current screen or active application window.
- Read on-screen documents and visual content.
- Inspect screenshots and image files.
- Help investigate visible screen errors.
- Gemini vision analysis requires a configured Gemini API key.

### 🌐 Web and live information

- Search the web and synthesize information from multiple pages.
- Research topics and retrieve current information.
- Look up weather, news, currency and cryptocurrency information.
- Retrieve sports scores and stock-related information through web research routes.

Live results require an internet connection; some synthesis and vision capabilities also require an AI provider key.

### ✉️ Email and communication

- Configure email account settings in the email settings dialog.
- Read and summarize inbox messages.
- Check unread email counts.
- Send email messages.
- Save, list and remove contacts.
- Open WhatsApp and send supported WhatsApp messages.

Email and messaging features require the relevant account configuration and may depend on the installed desktop/browser environment.

### ⏰ Productivity and memory

- Create reminders, alarms and scheduled commands.
- Maintain a voice-accessible to-do list.
- Save notes and recall supported conversation facts.
- Keep session history and persistent memory in local application data.
- Use Incognito mode and security/passcode controls where configured.

### 🧩 Plugins and routines

Veera can load custom plugins from the root `plugins/` directory. The repository currently includes:

| Plugin | Purpose |
|---|---|
| `morning_routine.py` | Morning briefing with weather, news and pending tasks |
| `office_mode.py` | Opens a browser and prepares workstation volume |
| `sleep_mode.py` | Stops music and lowers brightness and volume |
| `system_diagnostics.py` | Reports CPU, RAM, disk and battery status |

You can list, reload and trigger supported plugins/routines through natural-language commands.

### 🎨 Graphical dashboard

- Dark cyberpunk/HUD-inspired CustomTkinter interface.
- Live assistant status and audio visualization.
- Chat feed and text command input.
- Floating Siri-style glow overlay.
- System tray background support.
- Theme selection and command palette.
- Dedicated AI API and email configuration dialogs.
- Welcome/setup guide.

## Technology Stack

| Area | Technologies |
|---|---|
| Language | Python 3.10 |
| Desktop UI | CustomTkinter, Tkinter, Pillow |
| Speech recognition | SpeechRecognition, PyAudio, Google Speech Recognition |
| Text-to-speech | Edge-TTS, pyttsx3, Windows SAPI |
| AI providers | Google Gemini, Groq Cloud, Ollama |
| System monitoring | psutil |
| Windows controls | pycaw, comtypes, screen-brightness-control, Windows APIs |
| HTTP and web access | requests, Python urllib |
| Plugins | Python-based dynamic plugin loader |
| Packaging | PyInstaller spec files, Inno Setup |

## Repository Structure

```text
Veera-Ai-/
├── assets/
│   ├── veera_logo.ico
│   └── veera_logo.png
├── plugins/
│   ├── morning_routine.py
│   ├── office_mode.py
│   ├── sleep_mode.py
│   └── system_diagnostics.py
├── src/
│   └── veera/
│       ├── agents/              # PC automation, vision and web research
│       ├── core/
│       │   └── commands/        # Natural-language command routing
│       ├── services/            # Email, scheduler, media, security and live data
│       ├── state/               # Conversation history and persistent facts
│       ├── ui/                  # CustomTkinter dashboard and UI components
│       ├── utils/               # Paths and plugin loading/management
│       ├── cli_session.py
│       └── main.py
├── environment.yml              # Conda environment definition
├── requirements.txt             # Python dependencies
├── main.py                      # CLI launcher (or --gui switch)
├── gui.py                       # GUI launcher
├── run_veera.bat                # Windows launch script
├── run_friday_gui.bat           # Windows GUI launch script
├── veera.spec                   # PyInstaller build configuration
├── veera_onefile.spec           # One-file PyInstaller configuration
└── installer.iss                # Inno Setup installer definition
```

## Installation

### Requirements

- Windows 10 or Windows 11 is recommended. The dashboard, audio playback, system controls and installer contain Windows-specific integrations.
- Python 3.10.
- A working microphone and speakers/headphones for voice interaction.
- Internet access for online speech recognition, Edge-TTS, web services and cloud AI providers.
- Optional: Ollama installed locally if you want to use a local language model.

### 1. Clone the repository

```bash
git clone https://github.com/AbdulSamiwork/Veera-Ai-.git
cd Veera-Ai-
```

### 2. Create and activate a virtual environment

```bash
py -3.10 -m venv .venv
.venv\Scripts\activate
```

If the Python launcher is unavailable, create the environment with your Python 3.10 executable.

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

**Audio dependency note:** PyAudio installation can vary by Python version and Windows setup. If installation fails, install a compatible PyAudio wheel for your Python version and architecture, then rerun the requirements installation.

Alternatively, the repository includes a Conda environment definition:

```bash
conda env create -f environment.yml
conda activate veera
```

### 4. Launch Veera

**Command-line voice assistant:**

```bash
python main.py
```

**Graphical dashboard:**

```bash
python main.py --gui
```

Or launch the GUI directly:

```bash
python gui.py
```

On Windows, you can also use the included `run_veera.bat` and `run_friday_gui.bat` launch scripts.

## Configuration

### AI provider setup

1. Launch the graphical dashboard.
2. Open the AI/API settings dialog from the dashboard.
3. Add the API key for the provider you want to use (Gemini or Groq).
4. Select the provider strategy: `auto`, `gemini`, `groq` or `ollama`.
5. For Ollama, install and start Ollama locally and ensure the configured local URL and model are available.

The assistant also reads `GEMINI_API_KEY` and `GROQ_API_KEY` environment variables. API credentials can be stored in the application's local configuration. Keep them private and never commit real keys.

### Email setup

Open the Email Settings dialog in the dashboard and configure the account details required by the email service. Inbox reading and sending will not work until valid mail settings and provider access are in place.

### Local application data

Veera stores user configuration, conversation memory, audio settings, security state and cache files using its application data path helper. These files are created at runtime; they are not intended to be committed to the repository.

## Example Commands

Wake Veera with **"Hey Veera"** or **"Hey Friday"**, then try commands such as:

| Say | Action |
|---|---|
| "Open Chrome" | Launch Chrome |
| "Open Downloads" | Open the Downloads folder |
| "Set volume 40" | Set system volume |
| "Increase brightness" | Increase screen brightness |
| "What's my battery status?" | Read battery status |
| "Take a screenshot" | Capture the screen |
| "Analyze my screen" | Analyze the current screen (AI vision setup required) |
| "Research the latest AI news" | Run web research |
| "What's the weather in Lahore?" | Retrieve weather information |
| "Remind me in 20 minutes" | Create a reminder |
| "Show my todo list" | Read pending tasks |
| "Read my emails" | Read configured inbox messages |
| "List plugins" | Show available plugins |
| "Office mode" | Run the Office Mode routine |
| "Sleep mode" | Run the Sleep Mode routine |
| "System diagnostics" | Run the diagnostics plugin |

The exact supported phrases depend on the command router and configured services. Destructive system actions use confirmation safeguards where implemented.

## Build a Windows Executable

The repository includes PyInstaller specifications:

```bash
pyinstaller veera.spec
```

A one-file build configuration is also provided:

```bash
pyinstaller veera_onefile.spec
```

Review the relevant spec file and test the generated build on a clean Windows environment. The Inno Setup script `installer.iss` describes the Windows installer packaging workflow and expects the packaged application output in the configured `dist/Veera` directory.

## Development Notes

- Application source code lives under `src/veera/`.
- The root `main.py` adds `src/` to the Python import path and starts the CLI runtime by default.
- Use `python main.py --gui` or `python gui.py` to start the graphical interface.
- Command dispatch is organized into focused routers under `src/veera/core/commands/`.
- Reusable plugins belong in the root `plugins/` directory and should follow the existing `FridayPlugin` interface.
- Keep runtime credentials and personal data outside version control.
- Test voice, audio, automation and system-control features on a non-critical Windows environment before relying on them.

## Security and Privacy

- Never commit Gemini/Groq API keys, email passwords, passcodes or other secrets.
- Review any command before allowing it to change files, terminate processes or control system power.
- Use the security and Incognito controls according to your privacy requirements.
- Be mindful that speech recognition, cloud AI, web research and email features may send data to their configured external providers.
- Do not use real customer, personal or confidential information in public test logs or commits.

## License

No license file is currently present at the repository root. Unless a license is added, the project remains subject to its copyright holder's rights.

---

<div align="center">
  <strong>VEERA AI</strong><br />
  Your desktop. Your voice. Your assistant.
  <br /><br />
  <a href="https://github.com/AbdulSamiwork/Veera-Ai-">GitHub Repository</a>
</div>
