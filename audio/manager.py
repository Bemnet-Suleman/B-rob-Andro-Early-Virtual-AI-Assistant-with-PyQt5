import threading
import logging
import os
import json
from queue import Queue

import pyttsx3
import speech_recognition as sr
from vosk import Model, KaldiRecognizer
from PyQt5.QtMultimedia import QMediaPlayer, QMediaPlaylist, QMediaContent
from PyQt5.QtCore import QUrl

logger = logging.getLogger(__name__)

class AudioManager:
    """
    - Single TTS thread with queue (pyttsx3)
    - Speech recognition: Vosk first (offline), then Google fallback
    - Music playback with QMediaPlayer + QMediaPlaylist
    """

    def __init__(self, settings):
        self.settings = settings

        # ── TTS ENGINE & QUEUE ───────────────────────────────────────────────
        self.engine = pyttsx3.init("sapi5")
        saved_voice = settings.get_voice()
        if saved_voice:
            self.engine.setProperty("voice", saved_voice)

        self._speech_queue = Queue()
        self._speech_thread = threading.Thread(
            target=self._speech_worker, daemon=True
        )
        self._speech_thread.start()

        # ── MUSIC PLAYER ─────────────────────────────────────────────────────
        self.player = QMediaPlayer(None, QMediaPlayer.StreamPlayback)
        self.playlist = QMediaPlaylist()
        self.player.setPlaylist(self.playlist)
        self.player.setVolume(settings.get_volume())
        self.player.error.connect(self._on_player_error)
        self.player.stateChanged.connect(
            lambda s: logger.debug(f"Player state: {s}")
        )

        # ── SPEECH RECOGNITION ───────────────────────────────────────────────
        self.recognizer = sr.Recognizer()
        self.mic = sr.Microphone(sample_rate=10000)

        model_dir = os.path.join(os.path.dirname(__file__), "model")
        if not os.path.isdir(model_dir):
            raise FileNotFoundError(f"Vosk model not found in {model_dir}")
        self.vosk_model = Model(model_dir)
        self.vosk_recognizer = KaldiRecognizer(self.vosk_model,10000)

        self._callback = None
        self._bg_listener = None

    # ── PRIVATE: TTS WORKER ───────────────────────────────────────────────────
    def _speech_worker(self):
        while True:
            text = self._speech_queue.get()
            if text is None:
                break
            try:
                logger.debug(f"TTS → {text}")
                self.stop_listening()
                self.engine.say(text)
                self.engine.runAndWait()
            except Exception:
                logger.exception("Error during TTS")
            finally:
                if self._callback:
                    self.start_listening(self._callback)

    # ── PUBLIC: SPEAK ────────────────────────────────────────────────────────
    def speak(self, text: str):
        """Enqueue text for non-blocking TTS."""
        self._speech_queue.put(text)

    # ── PUBLIC: MUSIC CONTROL ───────────────────────────────────────────────
    def add_music_folder(self, folder: str):
        self.playlist.clear()
        abs_folder = os.path.abspath(folder)
        logger.info(f"Loading music from {abs_folder}")
        for fn in os.listdir(abs_folder):
            if fn.lower().endswith((".mp3", ".wav", ".m4a")):
                path = os.path.join(abs_folder, fn)
                logger.debug(f"  Adding track: {path}")
                url = QUrl.fromLocalFile(path)
                self.playlist.addMedia(QMediaContent(url))
        self.playlist.setCurrentIndex(0)
        logger.info(f"Playlist count: {self.playlist.mediaCount()}")

    def play_music(self, index: int = None):
        count = self.playlist.mediaCount()
        if count == 0:
            logger.warning("Playlist empty; nothing to play")
            return
        if index is not None:
            if 0 <= index < count:
                logger.info(f"Switching to index {index}")
                self.playlist.setCurrentIndex(index)
            else:
                logger.warning(f"Index {index} out of range 0–{count-1}")
                return
        logger.info("Starting playback")
        self.player.play()

    def stop_music(self):
        logger.info("Stopping playback")
        self.player.stop()

    def set_volume(self, vol: int):
        logger.info(f"Setting volume to {vol}")
        self.player.setVolume(vol)
        self.settings.set_volume(vol)

    def set_voice(self, voice_id: str):
        logger.info(f"Setting TTS voice to {voice_id}")
        self.engine.setProperty("voice", voice_id)
        self.settings.set_voice(voice_id)

    def _on_player_error(self, err):
        logger.error(f"MediaPlayer error ({err}): {self.player.errorString()}")

    # ── PUBLIC: SPEECH RECOGNITION ───────────────────────────────────────────
    def start_listening(self, callback):
        """
        Calibrate ambient noise once, then start non-blocking background listen.
        Vosk first, Google fallback.
        """
        self._callback = callback
        if self._bg_listener:
            # block until the previous listener tears down
            self._bg_listener(wait_for_stop=True)
            self._bg_listener = None

        # ambient noise calibration
        with self.mic as source:
            self.recognizer.adjust_for_ambient_noise(source, duration=1)
        def _audio_cb(recognizer, audio):
            txt = ""
            # 1) Vosk offline first
            try:
                    txt = recognizer.recognize_google(audio)
                    logger.debug(f"Google SR → {txt}")
            except Exception:
                    txt = ""
            # 2) fallback to Google if nothing from Vosk
            if not txt:
                raw = audio.get_raw_data()
                if self.vosk_recognizer.AcceptWaveform(raw):
                    res = json.loads(self.vosk_recognizer.Result())
                    txt = res.get("text", "").strip()
                    logger.debug(f"Vosk SR → {txt}")
            if txt and self._callback:
                self._callback(txt)

        # launch background listener
        self._bg_listener = self.recognizer.listen_in_background(
            self.mic, _audio_cb
        )
        logger.info("AudioManager: started background listening")

    def stop_listening(self):
        """Stop the background speech listener, blocking until closed."""
        if self._bg_listener:
            self._bg_listener(wait_for_stop=True)
            self._bg_listener = None
            logger.info("AudioManager: stopped listening")
