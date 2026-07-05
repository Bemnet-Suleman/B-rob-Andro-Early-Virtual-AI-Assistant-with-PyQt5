# B-rob AI Assistant

B-rob is a personal assistant built in Python for both Android (especially Pydroid 3) and Windows. It was created as a learning project while exploring Python libraries, user interfaces, voice recognition, automation, and networking.

The project started years ago as a small experiment. The first version was a single long script in [B-rob.ai.py](B-rob.ai.py) written while learning Python on a phone and tablet, and it kept growing as more features were added. Over time, it became too messy to maintain comfortably, so the project was reorganized into a more structured and presentable version that focuses on functionality and maintainability.

This repository now contains both the history of that journey and the newer, cleaner implementation.

---

## Why this project exists

This project was born out of curiosity and learning:

- It started as a personal Python experiment.
- It was developed mainly while using Pydroid 3 on mobile devices.
- The goal was to understand how to build a voice-driven assistant from scratch.
- It grew from a simple prototype into a more capable assistant with voice, keyboard, automation, and media features.
- It remains a hands-on project for learning, experimentation, and personal productivity.

---

## What B-rob can do

B-rob supports both voice and keyboard input and can act as a lightweight personal assistant.

### Core assistant features

- Voice input and text input
- Speech output using text-to-speech
- Wake-word style interaction
- Simple conversation and small talk
- Notes and text handling
- Open/save notes and display assistant responses
- Local music playback from a folder
- Time and date queries
- Web search and Wikipedia search
- Weather, news, stock, and crypto information
- Translation, dictionary lookups, calculations, and unit conversion
- Password generation, hashing, Base64 encoding/decoding
- Reminders, timers, and stopwatch support
- Bluetooth and Wi-Fi scanning capabilities
- Basic mouse and keyboard automation
- Screenshot capture
- Theme, volume, and voice settings
- MQTT-based communication for remote or companion-device interaction

---

## Project structure

The repository is organized into a more modular structure:

- [main.py](main.py) — application entry point
- [settings.py](settings.py) — persistent settings such as theme, volume, and voice
- [ui/main_window.py](ui/main_window.py) — main Qt-based user interface
- [commands/processor.py](commands/processor.py) — command handling and assistant logic
- [audio/manager.py](audio/manager.py) — speech recognition, speech synthesis, and music playback
- [sideapp.py](sideapp.py) — additional UI/demo functionality
- [audio/model](audio/model) — speech recognition model files (not included in version control)
- [audio/musics](audio/musics) — sample music folder used by the assistant

> The `audio/model` folder is ignored in Git because Vosk speech models are very large. Download a compatible model and extract it into `audio/model/` before running the app.

The original monolithic version remains available in [B-rob.ai.py](B-rob.ai.py) as a historical reference.

---

## Technologies used

The project is built around a combination of Python libraries and desktop/mobile-friendly tools:

- PyQt5 for the graphical user interface
- pyttsx3 for text-to-speech
- SpeechRecognition for capturing audio input
- Vosk for offline speech recognition support
- QMediaPlayer for local music playback
- requests and web APIs for weather, news, quotes, and more
- wikipedia for quick knowledge lookups
- pyautogui for basic automation
- pywifi and bleak for Wi-Fi and Bluetooth interactions
- paho-mqtt for simple message-based communication
- BeautifulSoup, googletrans, yfinance, pyjokes, and others for expanded features

---

## Getting started

### Requirements

Python 3.8 or newer is recommended.

Install the required packages:

```bash
pip install PyQt5 pyttsx3 SpeechRecognition vosk paho-mqtt pyautogui wikipedia pyjokes googletrans beautifulsoup4 yfinance requests python-whois pywifi bleak scapy
```

> Note: The Vosk Python package is required, but the offline Vosk speech model files are not included in this repository. Download any compatible model from https://alphacephei.com/vosk/models and extract it into `audio/model/`. A lightweight model such as `vosk-model-small-en-us-0.15` is recommended for testing.

### Run the app

From the project root:

```bash
python main.py
```

### On Android / Pydroid 3

The project was originally designed with mobile development in mind, especially for Pydroid 3. You can run the same Python code from Pydroid 3 if the required libraries are installed in the mobile environment.

> Some features may require internet access, microphone permission, and platform-specific support.

---

## Example commands

You can interact with B-rob in natural language or short commands such as:

- "Hello"
- "What time is it?"
- "Search Wikipedia for Python"
- "Play song 2"
- "Set a timer for 5 minutes"
- "Translate hello to French"
- "Scan bluetooth devices"
- "What is the weather in Nairobi?"
- "Take a screenshot"
- "Set theme dark"

---

## Notes about the project history

This project is not just a tool — it is also a story of growth:

- It began as a personal exploration of Python.
- It started in a single-file form because that was the simplest way to build fast on a small mobile device.
- It grew steadily as new ideas were added.
- Eventually, it became more structured to support further development.

That history is part of what makes the repository interesting: it shows how a simple experiment can evolve into a broader assistant project.

---

## Future ideas

Possible future improvements include:

- A cleaner mobile-friendly interface
- More natural voice conversation flow
- Offline command support improvements
- Better customization and plugin-style features
- Better voice command accuracy
- More automation workflows
- Expanded Bluetooth and IoT interaction

---

## About

B-rob is a personal project created by me, Bemnet Suleman, as a learning journey into Python, assistants, automation, and mobile-friendly software.

It is shared as-is for experimentation, learning, and personal use.
