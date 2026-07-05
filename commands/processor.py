# File: commands/processor.py
import os
import re
import sys
import random
import threading
import socket
import hashlib
import base64
import json
import xml.etree.ElementTree as ET
from email import message_from_bytes
import time
from datetime import datetime, date, timedelta
import pywifi
from pywifi import const
import asyncio
from bleak import BleakClient, BleakScanner
import wikipedia
import pyjokes
import requests
import whois
from googletrans import Translator
from urllib.parse import quote
from bs4 import BeautifulSoup
import subprocess
import webbrowser
import yfinance as yf
from functools import wraps
# ----------------------------
# Helpers: Number normalization
# ----------------------------
NUM_WORDS = {
    "zero":"0","one":"1","two":"2","three":"3","four":"4",
    "five":"5","six":"6","seven":"7","eight":"8","nine":"9",
    "ten":"10"
}
def normalize_numbers(text: str) -> str:
    """
    Replace written numbers zero…ten with digits so
    commands like “play song three” → “play song 3”.
    """
    tokens = text.split()
    out = []
    for tok in tokens:
        key = tok.lower().strip(".,?!")
        out.append(NUM_WORDS.get(key, tok))
    return " ".join(out)
# Helper to persist JSON data in a file
def _load_store(name):
    path = f"{name}.json"
    if os.path.exists(path):
        with open(path, "r") as f:
            return json.load(f)
    return {}

def _save_store(name, data):
    with open(f"{name}.json", "w") as f:
        json.dump(data, f, indent=2)

import requests

class TranslatorHelper:
    def __init__(self):
        self.lang_map = self.fetch_language_codes()

    def fetch_language_codes(self):
        url = "https://translate.googleapis.com/translate_a/l?client=gtx"
        try:
            response = requests.get(url)
            data = response.json()
            return {entry["name"].lower(): entry["language"] for entry in data}
        except:
            # Fallback for common languages
            return {
                "english": "en", "french": "fr", "amharic": "am", "spanish": "es",
                "japanese": "ja", "chinese": "zh-CN", "arabic": "ar", "russian": "ru"
            }

translator_helper = TranslatorHelper()


# ----------------------------
# Decorator for command methods
# ----------------------------
def command(pattern):
    """
    Tag a method with a compiled regex.  
    In __init__, all such methods are auto-registered.
    """
    def decorator(func):
        func._cmd_pattern = re.compile(pattern, re.IGNORECASE)
        return func
    return decorator

# ----------------------------
# Main processor
# ----------------------------
class CommandProcessor:
    def __init__(self, ui, audio):
        self.ui = ui
        self.audio = audio
        self.commands = {}
        self.reminders = {}
        self.timers = {}
        self.translator = Translator()
        # Auto-register all methods decorated with @command
        for name in dir(self):
            method = getattr(self, name)
            pat = getattr(method, "_cmd_pattern", None)
            if pat:
                self.commands[pat] = method

    def handle(self, raw_text: str) -> bool:
        """
        Normalize input, match each pattern, and invoke the first handler.
        Returns True if handled, else fallback.
        """
        text = normalize_numbers(raw_text.lower().strip())
        for pat, handler in self.commands.items():
            m = pat.match(text)
            if not m:
                continue
            handler(*m.groups())   # bound method → no self here
            return True

        # Fallback if no command matched
        self.ui.display_text("🤖 I'm not sure—ask me something else!")
        return False


    # ─── SIMPLE CHAT ─────────────────────────────────────────────────────────

    @command(r".*\b(hi|hey|hello|yo)\b.*")
    def greet(self, greeting):
        resp = f"{greeting.title()} Bemnet! 👋"
        self.ui.display_text(resp)
        self.audio.speak(resp)

    @command(r".*\bhow (?:are you|'s it going)\b.*")
    def how_are_you(self):
        resp = random.choice([
            "I’m doing great, thank you!",
            "All systems operational 😊",
            "Feeling ready to assist!"
        ])
        self.ui.display_text(resp)
        self.audio.speak(resp)

    @command(r".*\b(what(?:'s| is) your name)\b.*")
    def tell_name(self,group):
        reply = "I am Andro, your B-rob assistant."
        self.ui.display_text(reply)
        self.audio.speak(reply)

    @command(r".*\b(?:what(?:'s| is) the time|time)\b.*")
    def tell_time(self):
        now = datetime.now().strftime("%I:%M %p")
        msg = f"The time is {now}"
        self.ui.display_text(msg)
        self.audio.speak(msg)

    @command(r".*\b(?:what(?:'s| is) the date|date)\b.*")
    def tell_date(self):
        today = datetime.now().strftime("%A, %B %d, %Y")
        msg = f"Today's date is {today}"
        self.ui.display_text(msg)
        self.audio.speak(msg)

    @command(r".*\bthank(?:s| you)\b.*")
    def you_are_welcome(self):
        msg = "You're welcome!"
        self.ui.display_text(msg)
        self.audio.speak(msg)


    # ─── NOTE & FILE I/O ─────────────────────────────────────────────────────

    @command(r".*\bopen note\b.*")
    def open_note(self):
        self.ui.open_note()

    @command(r".*\bsave note\b.*")
    def save_note(self):
        self.ui.save_note()

    @command(r".*\b(?:clear|clear notes)\b.*")
    def clear_notes(self):
        self.ui.signal_bridge.clear_text_signal.emit()
        self.audio.speak("Notes cleared.")


    @command(r".*\bread notes\b.*")
    def read_notes(self):
        content = self.ui.text_area.toPlainText().strip()
        msg = content if content else "No notes to read."
        self.ui.display_text(msg)
        self.audio.speak(msg)


    # ─── WIKIPEDIA & WEB SEARCH ──────────────────────────────────────────────

    @command(r".*\b(?:search (?:wikipedia|wiki) for|wiki) (.+)")
    def wiki_search(self, query):
        try:
            summary = wikipedia.summary(query, sentences=2)
        except:
            summary = f"No info found for '{query}'."
        self.ui.display_text(summary)
        self.audio.speak(summary)

    @command(r".*\bsearch bing for (.+)")
    def web_search(self, query):
        url = f"https://www.bing.com/search?q={query.replace(' ', '%')}"
        self.ui.display_text(f"Searching the web for {query}")
        self.audio.speak(f"Searching the web for {query}")
        webbrowser.open(url)
    @command(r".*\bsearch google for (.+)")
    def web_search(self, query):
        url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
        self.ui.display_text(f"Searching the web for {query}")
        self.audio.speak(f"Searching the web for {query}")
        webbrowser.open(url)

    # ─── MUSIC CONTROL ────────────────────────────────────────────────────────

    @command(r".*\bplay (?:song )?(\d+)\b.*")
    def play_song(self, index):
        idx = int(index)
        self.audio.play_music(idx)
        msg = f"Playing track #{idx}"
        self.ui.display_text(msg)
        self.audio.speak(msg)

    @command(r".*\b(pause|stop music|stop)\b.*")
    def stop_music(self, _=None):
        self.audio.stop_music()
        self.ui.display_text("Music stopped.")
        self.audio.speak("Stopped playback.")

    @command(r".*\blist songs\b.*")
    def list_songs(self):
        count = self.audio.playlist.mediaCount()
        titles = [self.audio.playlist.media(i).canonicalUrl().fileName()
                  for i in range(count)]
        body = "\n".join(f"{i}: {t}" for i, t in enumerate(titles))
        self.ui.display_text("Playlist:\n" + body)
        self.audio.speak("Here are your songs.")


    # ─── SMALL-TALK & FUN ─────────────────────────────────────────────────────

    @command(r".*\btell me a joke\b.*")
    def tell_joke(self):
        joke = pyjokes.get_joke()
        self.ui.display_text(joke)
        self.audio.speak(joke)

    @command(r".*\bflip (?:a )?coin\b.*")
    def flip_coin(self):
        result = random.choice(["Heads", "Tails"])
        self.ui.display_text(f"Coin shows: {result}")
        self.audio.speak(result)

    @command(r".*\broll (?:a )?dice\b.*")
    def roll_dice(self):
        d = random.randint(1, 6)
        self.ui.display_text(f"You rolled a {d}")
        self.audio.speak(f"You rolled a {d}")

    @command(r".*\btell me something interesting\b.*")
    def interesting_fact(self):
        try:
            fact = requests.get("http://numbersapi.com/random/trivia", timeout=5).text
        except:
            fact = "Could not fetch a fact right now."
        self.ui.display_text(fact)
        self.audio.speak("Here’s something interesting.")
        self.audio.speak(fact)
    @command(r".*\b(riddle|tell me a riddle)\b.*")
    def random_riddle(self,group):
        try:
            r = requests.get("https://riddles-api.vercel.app/random", timeout=5).json()
            question = r["riddle"]["question"]
        except:
            question = "I can't find a riddle right now."
        self.ui.display_text(question)
        self.audio.speak(question)

    @command(r".*\bgive me advice\b.*")
    def give_advice(self):
        try:
            slip = requests.get("https://api.adviceslip.com/advice", timeout=5).json()
            advice = slip["slip"]["advice"]
        except:
            advice = "Always keep learning!"
        self.ui.display_text(advice)
        self.audio.speak(advice)

    @command(r".*\brecommend (?:a )?(movie|book)\b.*")
    def recommend_media(self, kind):
        samples = {
            "movie": ["Inception", "The Matrix", "Interstellar"],
            "book": ["1984", "The Hobbit", "The Alchemist"]
        }
        choice = random.choice(samples.get(kind, []))
        msg = f"You should check out: {choice}"
        self.ui.display_text(msg)
        self.audio.speak(msg)

    @command(r".*\bcompliment me\b.*")
    def compliment(self):
        lines = ["You have a great mind!", "Your code is elegant!", "You’re very creative!"]
        msg = random.choice(lines)
        self.ui.display_text(msg)
        self.audio.speak(msg)


    # ─── UTILITIES & CONVERSIONS ───────────────────────────────────────────────

    @command(r".*\bcalculate (.+)")
    def calculate(self, expr):
        try:
            result = eval(expr, {"__builtins__": {}})
            msg = f"{expr} = {result}"
        except:
            msg = "I can't calculate that."
        self.ui.display_text(msg)
        self.audio.speak(msg)

    @command(r".*\b(?:define|what does|meaning of) (?:the word )?(.+)")
    def define_word(self, word):
        word = word.strip()
        url = f"https://api.dictionaryapi.dev/api/v2/entries/en/{word}"
        try:
            response = requests.get(url)
            data = response.json()

            if isinstance(data, list) and data:
                meaning = data[0]["meanings"][0]["definitions"][0]["definition"]
                msg = f"Definition of '{word}': {meaning}"
            else:
                msg = f"Sorry, I couldn't find a definition for '{word}'."
        except Exception as e:
            msg = f"Error fetching definition for '{word}': {str(e)}"

        self.ui.display_text(msg)
        self.audio.speak(msg)
    @command(r".*\btranslate (.+?) to (\w+)")
    def translate_text(self, text, lang_name):
        lang_code = translator_helper.lang_map.get(lang_name.lower())
        if not lang_code:
            msg = f"Sorry, I don't recognize the language '{lang_name}'."
            self.ui.display_text(msg)
            self.audio.speak(msg)
            return

        try:
            url = "https://translate.googleapis.com/translate_a/single"
            params = {
                "client": "gtx",
                "sl": "auto",
                "tl": lang_code,
                "dt": "t",
                "q": text
            }
            response = requests.get(url, params=params)
            data = response.json()
            translated_text = data[0][0][0]
            msg = f"Translated to {lang_name}: {translated_text}"
        except Exception as e:
            msg = f"Translation failed: {str(e)}"

        self.ui.display_text(msg)
        self.audio.speak(msg)
        

    @command(r".*\bencode base64 (.+)")
    def encode_b64(self, text):
        enc = base64.b64encode(text.encode()).decode()
        self.ui.display_text(enc)
        self.audio.speak("Here is your Base64 encoded text.")

    @command(r".*\bdecode base64 (.+)")
    def decode_b64(self, data):
        try:
            dec = base64.b64decode(data.encode()).decode()
        except:
            dec = "Invalid Base64 string."
        self.ui.display_text(dec)
        self.audio.speak("Decoded Base64.")

    @command(r".*\bhash sha256 (.+)")
    def hash_sha256(self, text):
        h = hashlib.sha256(text.encode()).hexdigest()
        self.ui.display_text(h)
        self.audio.speak("SHA-256 hash generated.")

    @command(r".*\bhash md5 (.+)")
    def hash_md5(self, text):
        h = hashlib.md5(text.encode()).hexdigest()
        self.ui.display_text(h)
        self.audio.speak("MD5 hash generated.")

    @command(r".*\bpassword generate password of length (\d+)\b")
    def password_gen(self, length):
        import string
        n = int(length)
        pool = string.ascii_letters + string.digits + string.punctuation
        pw = "".join(random.choice(pool) for _ in range(n))
        self.ui.display_text(pw)
        self.audio.speak("Password generated.")

    @command(r".*\bconvert ([\d\.]+) (\w+) to (\w+)\b")
    def unit_convert(self, value, frm, to):
        table = {
            "km":1000, "m":1, "cm":0.01,
            "mm":0.001, "inch":0.0254,
            "ft":0.3048, "yard":0.9144,
            "mile":1609.34
        }
        try:
            fm = float(value)
            result = (fm * table[frm]) / table[to]
            msg = f"{fm} {frm} = {result:.3f} {to}"
        except:
            msg = "Unsupported conversion."
        self.ui.display_text(msg)
        self.audio.speak(msg)


    # ─── CREATIVE & ADVANCED ───────────────────────────────────────────────────

    @command(r".*\bweather in (\w+)\b.*")
    def weather(self, city):
        try:
            resp = requests.get(f"http://wttr.in/{city}?format=3", timeout=3).text
            msg = resp.strip()
        except:
            msg = f"Couldn't get weather for {city}."
        self.ui.display_text(msg)
        self.audio.speak(msg)

    @command(r".*\bstock price of (\w+)\b.*")
    def stock_price(self, symbol):
        try:
            url = f"https://financialmodelingprep.com/api/v3/quote/{symbol.upper()}?apikey=demo"
            data = requests.get(url, timeout=5).json()
            price = data[0]["price"]
            msg = f"{symbol.upper()} is ${price:.2f}"
        except:
            msg = f"Price lookup failed for {symbol}."
        self.ui.display_text(msg)
        self.audio.speak(msg)

    @command(r".*\bcrypto price of (\w+)\b.*")
    def crypto_price(self, coin):
        try:
            url = f"https://api.coingecko.com/api/v3/simple/price?ids={coin.lower()}&vs_currencies=usd"
            price = requests.get(url, timeout=5).json()[coin.lower()]["usd"]
            msg = f"1 {coin.capitalize()} = ${price:.2f}"
        except:
            msg = f"Lookup failed for {coin}."
        self.ui.display_text(msg)
        self.audio.speak(msg)

    @command(r".*\bnews headlines\b.*")
    def news_headlines(self):
        try:
            root = ET.fromstring(requests.get("http://feeds.bbci.co.uk/news/rss.xml", timeout=5).content)
            items = root.findall(".//item")[:3]
            body = "\n".join(f"{i+1}. {it.find('title').text}" for i, it in enumerate(items))
        except:
            body = "Could not fetch news."
        self.ui.display_text(body)
        self.audio.speak("Here are the top news headlines.")

    @command(r".*\bgive me a random quote\b.*")
    def random_quote(self):
        try:
            q = requests.get("https://zenquotes.io/api/random", timeout=5).json()[0]
            msg = f"“{q['q']}” —{q['a']}"
        except:
            msg = "Quote fetch failed."
        self.ui.display_text(msg)
        self.audio.speak("Here’s a quote for you.")

    @command(r".*\bwhat is my ip\b.*")
    def public_ip(self):
        try:
            ip = requests.get("https://api.ipify.org", timeout=3).text
        except:
            ip = "unknown"
        msg = f"Your public IP: {ip}"
        self.ui.display_text(msg)
        self.audio.speak(f"Your IP is {ip}.")

    @command(r".*\bwho made you\b.*")
    def who_made_you(self):
        msg = "I was created by the great Bemnet Suleman."
        self.ui.display_text(msg)
        self.audio.speak(msg)

    @command(r".*\b(help|commands)\b.*")
    def list_commands(self, _=None):
        body = "\n".join(sorted(p.pattern for p in self.commands))
        self.ui.display_text("Available commands:\n" + body)
        self.audio.speak("I've listed all commands.")
    @command(r"(exit|quit|bye)\b")
    def exit_app(self, _=None):
        self.ui.display_text("Shutting down—goodbye!")
        self.audio.speak("Bye Bemnet! See you later.")
        sys.exit(0)
    @command(r"set timer (\d+)\s*(seconds|second|minutes|minute|hours|hour)")
    def set_timer(self, amount, unit):
        secs = int(amount) * {"second":1, "seconds":1,
                              "minute":60, "minutes":60,
                              "hour":3600, "hours":3600}[unit.lower()]
        name = f"timer_{len(self.timers)+1}"
        timer = threading.Timer(secs, self._timer_finished, args=(name,))
        timer.start()
        self.timers[name] = timer
        msg = f"Timer set for {amount} {unit}."
        self.ui.display_text(msg)
        self.audio.speak(msg)

    def _timer_finished(self, name):
        self.ui.display_text("⏰ Timer finished!")
        self.audio.speak("Your timer is up!")
        del self.timers[name]

    @command(r"cancel timer")
    def cancel_timer(self):
        if not self.timers:
            msg = "No active timers to cancel."
        else:
            for t in list(self.timers.values()):
                t.cancel()
            self.timers.clear()
            msg = "All timers cancelled."
        self.ui.display_text(msg)
        self.audio.speak(msg)

    @command(r"start stopwatch")
    def start_stopwatch(self):
        self.stopwatch_start = datetime.now()
        msg = "Stopwatch started."
        self.ui.display_text(msg)
        self.audio.speak(msg)

    @command(r"stop stopwatch")
    def stop_stopwatch(self):
        if not self.stopwatch_start:
            msg = "Stopwatch was not running."
        else:
            elapsed = datetime.now() - self.stopwatch_start
            msg = f"Stopwatch: {elapsed}"
            self.stopwatch_start = None
        self.ui.display_text(msg)
        self.audio.speak(msg)
    @command(r"\b(location|my location|where am i)\b")
    def get_location(self, _=None):
        try:
            r = requests.get("https://ipinfo.io/json", timeout=3).json()
            city = r.get("city", "")
            region = r.get("region", "")
            loc = f"{city}, {region}"
        except Exception:
            loc = "Unknown location"
        self.ui.display_text(f"Your location: {loc}")
        self.audio.speak(f"I think you're in {loc}.")
    @command(r"set theme (\w+)")
    def set_theme(self, theme):
        self.ui.apply_theme(theme)
        self.ui.display_text(f"Theme set to {theme}")
        self.audio.speak(f"Theme changed to {theme}")

    @command(r"set volume (\d+)")
    def set_volume(self, level):
        vol = max(0, min(100, int(level)))
        self.audio.set_volume(vol)
        self.ui.display_text(f"Volume set to {vol}")
        self.audio.speak(f"Volume at {vol} percent")

    @command(r"set voice (male|female)")
    def set_voice(self, gender):
        voice_id = {"male": 0, "female": 1}[gender.lower()]
        voices = self.audio.engine.getProperty("voices")
        chosen = voices[voice_id].id
        self.audio.set_voice(chosen)
        self.ui.display_text(f"Voice set to {gender}")
        self.audio.speak(f"{gender} voice selected")
    @command(r".*\btype (.+)")
    def type_text(self, text):
        import pyautogui
        pyautogui.write(text, interval=0.05)
        self.audio.speak("Text typed.")
    @command(r".*\bclick at (\d+)[,\.\s]*(\d+)")
    def click_at(self, x, y):
        import pyautogui
        pyautogui.click(int(x), int(y))
        self.audio.speak(f"Clicked at {x}, {y}")
    @command(r".*\bdouble click at (\d+)[,\.\s]*(\d+)")
    def double_click(self, x, y):
        import pyautogui
        pyautogui.doubleClick(int(x), int(y))
        self.audio.speak(f"Double clicked at {x}, {y}")
    @command(r".*\bright click at (\d+)[,\.\s]*(\d+)")
    def right_click(self, x, y):
        import pyautogui
        pyautogui.rightClick(int(x), int(y))
        self.audio.speak(f"Right clicked at {x}, {y}")
    @command(r".*\bdrag from (\d+)[,\.\s]*(\d+)\s+to\s+(\d+)[,\.\s]*(\d+)")
    def drag_mouse(self, x1, y1, x2, y2):
        import pyautogui
        pyautogui.moveTo(int(x1), int(y1))
        pyautogui.mouseDown()
        pyautogui.moveTo(int(x2), int(y2))
        pyautogui.mouseUp()
        self.audio.speak(f"Dragged from {x1}, {y1} to {x2}, {y2}")
    @command(r".*\bdrag from (\d+)[,\.\s]*(\d+)")
    def drag_mouse(self, x1, y1):
        import pyautogui
        pyautogui.moveTo(int(x1), int(y1))
        pyautogui.press("ctrl")
    @command(r".*\btake screenshot")
    def take_screenshot(self):
        import pyautogui
        screenshot = pyautogui.screenshot()
        screenshot.save("screenshot.png")
        self.audio.speak("Screenshot saved.")
    @command(r".*\bscan normal bluetooth devices")
    def scan_bluetooth(self):
        import bluetooth
        devices = bluetooth.discover_devices(duration=8, lookup_names=True)
        msg = "Found devices:\n" + "\n".join([f"{name} ({addr})" for addr, name in devices])
        self.ui.display_text(msg)
        self.audio.speak("Bluetooth scan complete.")
    @command(r".*\bscan bluetooth devices")
    def scan_ble_devices(self):
        import asyncio
        from bleak import BleakScanner

        async def scan():
            devices = await BleakScanner.discover()
            msg = "Found BLE devices:\n" + "\n".join([f"{d.name} ({d.address})" for d in devices])
            self.ui.display_text(msg)
            self.audio.speak("Bluetooth scan complete.")

        try:
            asyncio.run(scan())
        except RuntimeError:
            # Fallback for environments with an active event loop
            loop = asyncio.get_event_loop()
            if loop.is_running():
                import threading
                threading.Thread(target=lambda: asyncio.run(scan())).start()
            else:
                loop.run_until_complete(scan())

    @command(r".*\bread bluetooth value from (.+)")
    def read_ble_value(self, device_name):

        CHARACTERISTIC_UUID = "0000ffe1-0000-1000-8000-00805f9b34fb"

        async def read():
            devices = await BleakScanner.discover()
            for d in devices:
                if d.name and d.name.lower() == device_name.lower():
                    async with BleakClient(d.address) as client:
                        value = await client.read_gatt_char(CHARACTERISTIC_UUID)
                        self.audio.speak(f"Value from {device_name}: {value.decode()}")
                        return
            self.audio.speak(f"Device {device_name} not found.")

        try:
            asyncio.run(read())
        except RuntimeError:
            threading.Thread(target=lambda: asyncio.run(read())).start()

    @command(r".*\blist bluetooth services for (.+)")
    def list_ble_services(self, device_name):
        async def list_services():
            devices = await BleakScanner.discover()
            for d in devices:
                if d.name and d.name.lower() == device_name.lower():
                    async with BleakClient(d.address) as client:
                        services = await client.get_services()
                        msg = "\n".join([f"{s.uuid}: {s.description}" for s in services])
                        self.ui.display_text(msg)
                        self.audio.speak("Services listed.")
                        return
            self.audio.speak(f"Device {device_name} not found.")

        try:
            asyncio.run(list_services())
        except RuntimeError:
            threading.Thread(target=lambda: asyncio.run(list_services())).start()

    @command(r".*\bsend bluetooth message (.+) to (.+)")
    def send_ble_message(self, message, device_name):
        CHARACTERISTIC_UUID = "0000ffe1-0000-1000-8000-00805f9b34fb"  # Replace with actual UUID

        async def send():
            devices = await BleakScanner.discover()
            for d in devices:
                if d.name and d.name.lower() == device_name.lower():
                    async with BleakClient(d.address) as client:
                        await client.write_gatt_char(CHARACTERISTIC_UUID, message.encode())
                        self.audio.speak(f"Message sent to {device_name}")
                        return
            self.audio.speak(f"Device {device_name} not found.")

        try:
            asyncio.run(send())
        except RuntimeError:
            threading.Thread(target=lambda: asyncio.run(send())).start()

    @command(r".*\bconnect to bluetooth (.+)")
    def connect_ble_device(self, device_name):
        async def connect():
            devices = await BleakScanner.discover()
            for d in devices:
                if d.name and d.name.lower() == device_name.lower():
                    async with BleakClient(d.address) as client:
                        connected = await client.is_connected()
                        msg = f"Connected to {device_name}" if connected else f"Failed to connect to {device_name}"
                        self.ui.display_text(msg)
                        self.audio.speak(msg)
                        return
            self.audio.speak(f"Device {device_name} not found.")

        try:
            asyncio.run(connect())
        except RuntimeError:
            threading.Thread(target=lambda: asyncio.run(connect())).start()

    @command(r".*\blist wifi networks")
    def list_wifi_networks(self):
        wifi = pywifi.PyWiFi()
        iface = wifi.interfaces()[0]
        iface.scan()
        time.sleep(2)
        results = iface.scan_results()
        msg = "Available networks:\n" + "\n".join([r.ssid for r in results])
        self.ui.display_text(msg)
        self.audio.speak("Wi-Fi scan complete.")
    @command(r".*\bdisconnect wifi")
    def disconnect_wifi(self):
        wifi = pywifi.PyWiFi()
        iface = wifi.interfaces()[0]
        iface.disconnect()
        self.audio.speak("Disconnected from Wi-Fi.")

    @command(r".*\bconnect to wifi (.+) with password (.+)")
    def connect_wifi(self, ssid, password):
        wifi = pywifi.PyWiFi()
        iface = wifi.interfaces()[0]
        profile = pywifi.Profile()
        profile.ssid = ssid
        profile.key = password
        profile.auth = const.AUTH_ALG_OPEN
        profile.akm.append(const.AKM_TYPE_WPA2PSK)
        profile.cipher = const.CIPHER_TYPE_CCMP
        iface.remove_all_network_profiles()
        iface.connect(iface.add_network_profile(profile))
        self.audio.speak(f"Connecting to {ssid}")
    @command(r".*\bping (.+)")
    def ping_host(self, host):
        from scapy.all import sr1, ICMP, IP
        reply = sr1(IP(dst=host)/ICMP(), timeout=2, verbose=0)
        msg = f"{host} is reachable." if reply else f"{host} did not respond."
        self.ui.display_text(msg)
        self.audio.speak(msg)
    @command(r".*\bsniff traffic for (\d+) seconds")
    def sniff_traffic(self, duration):
        from scapy.all import sniff
        packets = sniff(timeout=int(duration))
        msg = f"Captured {len(packets)} packets in {duration} seconds."
        self.ui.display_text(msg)
        self.audio.speak(msg)

    @command(r".*\badvanced scan ports on (.+)")
    def scan_ports(self, host):
        from scapy.all import sr, IP, TCP
        ports = [22, 80, 443, 8080]
        packets = [IP(dst=host)/TCP(dport=p, flags="S") for p in ports]
        answers, _ = sr(packets, timeout=2, verbose=0)
        open_ports = [r[TCP].dport for s, r in answers if r[TCP].flags == "SA"]
        msg = f"Open ports on {host}: {open_ports}" if open_ports else f"No open ports found on {host}."
        self.ui.display_text(msg)
        self.audio.speak(msg)

    @command(r"scan ports on ([\w\.\-]+)")
    def scan_ports(self, host):
        """Scan common ports (1–1024)."""
        open_ports = []
        for port in range(1, 1025):
            s = socket.socket()
            s.settimeout(0.2)
            if s.connect_ex((host, port)) == 0:
                open_ports.append(str(port))
            s.close()
        msg = "Open ports: " + (", ".join(open_ports) if open_ports else "None found")
        self.ui.display_text(msg)
        self.audio.speak("Port scan complete.")
    @command(r"\b(who is|who's|do you know who is|do you know who's)\b (.+)")
    def whois_lookup(self, domain):
        """Perform a WHOIS lookup (requires python-whois)."""
        try:
            info = whois.whois(domain)
            txt = str(info)[:500] + "..."
        except Exception:
            txt = "WHOIS lookup failed."
        self.ui.display_text(txt)
        self.audio.speak("WHOIS lookup complete.")
    @command(r"encrypt caesar (.+?) with (\d+)")
    def encrypt_caesar(self, text, shift):
        """Simple Caesar cipher."""
        k = int(shift)
        def shift_chr(c):
            if c.isalpha():
                base = 'A' if c.isupper() else 'a'
                return chr((ord(c)-ord(base)+k)%26 + ord(base))
            return c
        res = "".join(shift_chr(c) for c in text)
        self.ui.display_text(res)
        self.audio.speak("Text encrypted.")

    @command(r"decrypt caesar (.+?) with (\d+)")
    def decrypt_caesar(self, text, shift):
        k = int(shift)
        def shift_chr(c):
            if c.isalpha():
                base = 'A' if c.isupper() else 'a'
                return chr((ord(c)-ord(base)-k)%26 + ord(base))
            return c
        res = "".join(shift_chr(c) for c in text)
        self.ui.display_text(res)
        self.audio.speak("Text decrypted.")

    @command(r"remind me to (.+) at (\d{1,2}:\d{2})")
    def set_reminder(self, task, tstr):
        """Schedule a one-time reminder."""
        hh, mm = map(int, tstr.split(":"))
        now = datetime.now()
        target = now.replace(hour=hh, minute=mm, second=0, microsecond=0)
        if target <= now:
            target += timedelta(days=1)
        delay = (target - now).total_seconds()
        tid = len(self.reminders) + 1
        t = threading.Timer(delay,
                            lambda: (self.ui.display_text(f"🔔 Reminder: {task}"),
                                    self.audio.speak(f"Reminder: {task}")))
        t.start()
        self.reminders[tid] = t
        msg = f"Reminder set for {tstr}: {task}"
        self.ui.display_text(msg)
        self.audio.speak("Reminder scheduled.")

    @command(r"play rock paper scissors (rock|paper|scissors)")
    def rps(self, choice):
        comp = random.choice(["rock", "paper", "scissors"])
        win = {"rock":"scissors", "paper":"rock", "scissors":"paper"}
        if choice == comp:
            res = "Tie!"
        elif win[choice] == comp:
            res = "You win!"
        else:
            res = "You lose!"
        msg = f"You: {choice} • CPU: {comp} → {res}"
        self.ui.display_text(msg)
        self.audio.speak(res)

    @command(r"days until (\d{4}-\d{2}-\d{2})")
    def days_until(self, datestr):
        """Compute days until a given YYYY-MM-DD date."""
        try:
            target = datetime.strptime(datestr, "%Y-%m-%d").date()
            today = date.today()
            delta = (target - today).days
            msg = f"{delta} days until {datestr}"
        except Exception:
            msg = "Invalid date format; use YYYY-MM-DD."
        self.ui.display_text(msg)
        self.audio.speak(msg)

    @command(r"synonyms for (\w+)")
    def synonyms(self, word):
        """Fetch synonyms from Datamuse."""
        url = f"https://api.datamuse.com/words?rel_syn={word}"
        try:
            data = requests.get(url, timeout=5).json()[:5]
            words = [d["word"] for d in data]
            msg = "Synonyms: " + ", ".join(words)
        except Exception:
            msg = "Could not fetch synonyms."
        self.ui.display_text(msg)
        self.audio.speak(msg)

    @command(r"rhymes with (\w+)")
    def rhymes(self, word):
        url = f"https://api.datamuse.com/words?rel_rhy={word}"
        try:
            data = requests.get(url, timeout=5).json()[:5]
            words = [d["word"] for d in data]
            msg = "Rhymes: " + ", ".join(words)
        except Exception:
            msg = "Could not fetch rhymes."
        self.ui.display_text(msg)
        self.audio.speak(msg)

    @command(r"spell word (\w+)")
    def spell_word(self, w):
        letters = " ".join(list(w.upper()))
        self.ui.display_text(letters)
        self.audio.speak(letters)

    @command(r"pig latin (.+)")
    def pig_latin(self, phrase):
        def convert(word):
            vowels = "aeiou"
            w = word.lower()
            if w[0] in vowels:
                return w + "way"
            for i, c in enumerate(w):
                if c in vowels:
                    return w[i:] + w[:i] + "ay"
            return w + "ay"
        out = " ".join(convert(w) for w in phrase.split())
        self.ui.display_text(out)
        self.audio.speak("Converted to Pig Latin.")
        self.audio.speak(out)

    @command(r"quote")
    def random_quote(self):
        """Fetch a random quote from ZenQuotes."""
        try:
            q = requests.get("https://zenquotes.io/api/random").json()[0]
            msg = f"“{q['q']}” —{q['a']}"
        except Exception:
            msg = "Could not fetch a quote."
        self.ui.display_text(msg)
        self.audio.speak("Here is a quote for you.")
        self.audio.speak(msg)

    @command(r"cat fact")
    def cat_fact(self):
        try:
            f = requests.get("https://catfact.ninja/fact", timeout=5).json()["fact"]
        except Exception:
            f = "Could not fetch a cat fact."
        self.ui.display_text(f)
        self.audio.speak("Cat fact incoming.")
        self.audio.speak(f)

    @command(r"dog fact")
    def dog_fact(self):
        try:
            f = requests.get("https://dog-api.kinduff.com/api/facts?number=1", timeout=5).json()["facts"][0]
        except Exception:
            f = "Could not fetch a dog fact."
        self.ui.display_text(f)
        self.audio.speak("Dog fact incoming.")
        self.audio.speak(f)

    @command(r"random trivia")
    def random_trivia(self):
        try:
            r = requests.get("https://opentdb.com/api.php?amount=1&type=multiple", timeout=5).json()["results"][0]
            q, c = r["question"], r["correct_answer"]
            msg = f"Trivia: {q}\nAnswer: {c}"
        except Exception:
            msg = "Could not fetch trivia."
        self.ui.display_text(msg)
        self.audio.speak("Here is some trivia.")
        self.audio.speak(msg)

    @command(r"random poem")
    def random_poem(self):
        try:
            p = requests.get("https://poetrydb.org/random/1", timeout=5).json()[0]
            lines = "\n".join(p["lines"])
        except Exception:
            lines = "Could not fetch a poem."
        self.ui.display_text(lines)
        self.audio.speak("Enjoy this poem.")
        self.audio.speak(lines)

    @command(r"choose between (.+) or (.+)")
    def choose_between(self, a, b):
        pick = random.choice([a, b])
        msg = f"I choose: {pick}"
        self.ui.display_text(msg)
        self.audio.speak(pick)

    @command(r"mortgage calculator (\d+(?:\.\d+)?) at (\d+(?:\.\d+)?)% for (\d+) years")
    def mortgage_calc(self, principal, yearly_rate, years):
        P = float(principal)
        r = float(yearly_rate) / 100 / 12
        n = int(years) * 12
        M = P * r * (1 + r) ** n / ((1 + r) ** n - 1)
        msg = f"Monthly payment: ${M:.2f}"
        self.ui.display_text(msg)
        self.audio.speak(msg)


    @command(r".*\btrack expenses\s+(\d+(?:\.\d+)?)\s+(\w+)\b.*")
    def track_expenses(self, amount, category):
        amount = float(amount)
        store = _load_store("expenses")
        store.setdefault("items", []).append({"amount": amount, "category": category})
        _save_store("expenses", store)
        msg = f"Tracked expense: {amount:.2f} for {category}."
        self.ui.display_text(msg)
        self.audio.speak(msg)

    @command(r".*\bforecast budget\b.*")
    def forecast_budget(self):
        store = _load_store("expenses").get("items", [])
        if not store:
            msg = "No expenses recorded yet."
        else:
            total = sum(item["amount"] for item in store)
            avg = total / len(store)
            forecast = avg * 30
            msg = f"30-day forecast: {forecast:.2f} (avg {avg:.2f}/day)."
        self.ui.display_text(msg)
        self.audio.speak(msg)

    @command(r".*\bsplit bill\s+(\d+(?:\.\d+)?)\s+(\d+)\b.*")
    def split_bill(self, total, people):
        total, people = float(total), int(people)
        share = total / people
        msg = f"Each pays: {share:.2f}."
        self.ui.display_text(msg)
        self.audio.speak(msg)

    @command(r".*\bconvert currency historic\s+(\d+(?:\.\d+)?)\s+([A-Za-z]{3})\s+([A-Za-z]{3})\s+(\d+(?:\.\d+)?)\b.*")
    def convert_currency_historic(self, amount, frm, to, rate):
        amount, rate = float(amount), float(rate)
        converted = amount * rate
        msg = f"{amount:.2f} {frm.upper()} → {converted:.2f} {to.upper()} (@{rate:.4f})."
        self.ui.display_text(msg)
        self.audio.speak(msg)


    # Data Analytics & Reporting

    @command(r'(?s).*\bgenerate pivot table\s+"(.+)"')
    def generate_pivot_table(self, csv_text):
        lines = csv_text.strip().splitlines()
        if len(lines) < 2:
            msg = "Need header + at least one data row."
        else:
            headers = lines[0].split(",")[:2]
            pivot = {}
            for row in lines[1:]:
                a, b = [c.strip() for c in row.split(",")[:2]]
                pivot.setdefault(a, {}).setdefault(b, 0)
                pivot[a][b] += 1
            cols2 = sorted({k for sub in pivot.values() for k in sub})
            table = ",".join([headers[0]] + cols2) + "\n"
            for k1, sub in pivot.items():
                row = [str(sub.get(k2, 0)) for k2 in cols2]
                table += ",".join([k1] + row) + "\n"
            msg = table
        self.ui.display_text(msg)
        self.audio.speak("Pivot table generated.")

    @command(r".*\bdetect outliers\s+(.+)$")
    def detect_outliers(self, nums):
        try:
            values = [float(x) for x in nums.split()]
            mean = sum(values)/len(values)
            std = (sum((x-mean)**2 for x in values)/len(values))**0.5
            outs = [x for x in values if abs(x-mean) > 2*std]
            msg = f"Outliers: {outs}" if outs else "No outliers."
        except:
            msg = "Provide numbers separated by spaces."
        self.ui.display_text(msg)
        self.audio.speak(msg)

    @command(r'(?s).*\bcorrelation analysis\s+"(.+)"')
    def correlation_analysis(self, data_text):
        try:
            lines = data_text.strip().splitlines()
            x = [float(v) for v in lines[0].split()]
            y = [float(v) for v in lines[1].split()]
            n = len(x)
            mx, my = sum(x)/n, sum(y)/n
            cov = sum((xi-mx)*(yi-my) for xi,yi in zip(x,y))/n
            sx = (sum((xi-mx)**2 for xi in x)/n)**0.5
            sy = (sum((yi-my)**2 for yi in y)/n)**0.5
            corr = cov/(sx*sy) if sx and sy else 0.0
            msg = f"Pearson r: {corr:.4f}"
        except:
            msg = "Need two lines of numbers."
        self.ui.display_text(msg)
        self.audio.speak(msg)

    @command(r".*\bvisualize trend\s+(.+)$")
    def visualize_trend(self, nums):
        try:
            vals = [float(v) for v in nums.split()]
            n = len(vals)
            xs = list(range(n))
            mx, my = sum(xs)/n, sum(vals)/n
            num = sum((xi-mx)*(yi-my) for xi,yi in zip(xs, vals))
            den = sum((xi-mx)**2 for xi in xs)
            slope = num/den if den else 0.0
            direction = "increasing" if slope>0 else "decreasing" if slope<0 else "stable"
            msg = f"Trend: {direction} (slope={slope:.4f})"
        except:
            msg = "Provide a series of numbers."
        self.ui.display_text(msg)
        self.audio.speak(msg)


    # Health & Fitness

    @command(r".*\bcompute bmi\s+(\d+(?:\.\d+)?)\s+(\d+(?:\.\d+)?)\b.*")
    def compute_bmi(self, weight, height):
        w, h = float(weight), float(height)
        bmi = w / (h**2)
        msg = f"Your BMI: {bmi:.2f}"
        self.ui.display_text(msg)
        self.audio.speak(msg)

    @command(r".*\bsuggest workout\b.*")
    def suggest_workout(self):
        opts = ["20m HIIT","30m jog","15m yoga","5×5 circuit","45m bike ride"]
        idx = getattr(self, "workout_idx", 0)
        self.workout_idx = idx + 1
        msg = f"Try: {opts[idx % len(opts)]}"
        self.ui.display_text(msg)
        self.audio.speak(msg)

    @command(r".*\blog water intake\s+(\d+(?:\.\d+)?)\b.*")
    def log_water_intake(self, liters):
        l = float(liters)
        store = _load_store("water")
        store.setdefault("intake", []).append(l)
        _save_store("water", store)
        total = sum(store["intake"])
        msg = f"Logged {l:.2f}L today (total {total:.2f}L)."
        self.ui.display_text(msg)
        self.audio.speak(msg)

    @command(r".*\bnutrition info\s+(\w+)\b.*")
    def nutrition_info(self, food):
        data = {
            "apple":{"cal":95,"prot":0.5},
            "banana":{"cal":105,"prot":1.3},
            "egg":{"cal":78,"prot":6.3},
            "rice":{"cal":206,"prot":4.3}
        }
        info = data.get(food.lower())
        msg = (f"{food.title()}: {info['cal']} kcal, {info['prot']}g protein."
            if info else f"No data for '{food}'.")
        self.ui.display_text(msg)
        self.audio.speak(msg)


    # Education & Language

    @command(r".*\bexplain concept\s+(\w+)\b.*")
    def explain_concept(self, key):
        """
        Explains a concept using a local dictionary first.
        If not found, fetches a brief explanation from Wikipedia.
        """
        key = key.lower()
        local_definitions = {
            "photosynthesis": "Photosynthesis is the process by which green plants convert sunlight into chemical energy.",
            "gravity": "Gravity is the force of attraction between masses.",
            "blockchain": "Blockchain is a decentralized digital ledger used to record transactions securely.",
            "bemnet":"One of the great minds of human history",
            "me":"Lazy as bitch"
        }

        if key in local_definitions:
            explanation = local_definitions[key]
        else:
            # Try Wikipedia summary
            try:
                url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{key}"
                resp = requests.get(url)
                if resp.ok and "extract" in resp.json():
                    explanation = resp.json()["extract"]
                else:
                    explanation = f"Sorry, I couldn’t find an explanation for '{key}'."
            except Exception:
                explanation = f"Error retrieving explanation for '{key}'."

        self.ui.display_text(explanation)
        self.audio.speak(explanation)


    @command(r".*\bsolve equation\s+(.+)$")
    def solve_equation(self, expr):
        try:
            result = eval(expr, {"__builtins__": {}}, {})
            msg = f"{expr} = {result}"
        except:
            msg = "Invalid expression."
        self.ui.display_text(msg)
        self.audio.speak(msg)

    @command(r".*\bflashcards quiz\b.*")
    def flashcards_quiz(self):
        cards = [("OOP","Object-Oriented Programming"),
                ("HTTP","HyperText Transfer Protocol"),
                ("API","Application Programming Interface")]
        idx = getattr(self, "quiz_idx", 0)
        self.quiz_idx = idx + 1
        term, ans = cards[idx % len(cards)]
        msg = f"{term}: {ans}"
        self.ui.display_text(msg)
        self.audio.speak(msg)

    @command(r".*\btranslate pronunciation\s+(\w+)\b.*")
    def translate_pronunciation(self, word):
        # Built-in IPA dictionary
        ipa = {
            "hello": "həˈloʊ",
            "world": "wɜːrld",
            "python": "ˈpaɪθɑːn",
            "assistant": "əˈsɪstənt",
            "language": "ˈlæŋɡwɪdʒ",
            "speech": "spiːtʃ",
            "command": "kəˈmænd",
            "scale": "skeɪl",
            "encrypt": "ɪnˈkrɪpt",
            "pronunciation": "prəˌnʌnsiˈeɪʃən"
        }

        word_lower = word.lower()
        pron = ipa.get(word_lower)

        # Fallback using eng_to_ipa
        if not pron:
            try:
                import eng_to_ipa as ipa_lib
                pron = ipa_lib.convert(word_lower)
            except Exception:
                pron = f"No IPA found for '{word}'."

        # Optional tablettic hint
        hint = ""
        if pron and isinstance(pron, str) and pron != word:
            syllables = pron.count(".") + 1
            stress = "primary" if "ˈ" in pron else "none"
            hint = f" ({syllables} syllables, {stress} stress)"

        self.ui.display_text(f"{word} → {pron}{hint}")
        self.audio.speak(pron if isinstance(pron, str) else "Pronunciation not available.")



    # Accessibility & Assistive Tools

    @command(r".*\bscreen reader\b.*")
    def screen_reader(self):
        txt = self.ui.text_area.toPlainText().strip()
        msg = txt or "Nothing to read."
        self.ui.display_text(msg)
        self.audio.speak(msg)

    @command(r".*\b(check|read|scan)\s+(my\s+)?(emails|gmail|inbox)\b.*")
    def read_and_download_attachments(self):
        token = getattr(self, "gmail_token", None)
        if not token:
            msg = "Gmail access token not set."
            self.ui.display_text(msg)
            self.audio.speak(msg)
            return

        headers = {"Authorization": f"Bearer {token}"}
        query = "has:attachment filename:(zip OR docx)"
        r = requests.get(
            f"https://gmail.googleapis.com/gmail/v1/users/me/messages?q={query}",
            headers=headers
        )

        if not r.ok:
            msg = f"Failed to fetch emails: {r.text}"
            self.ui.display_text(msg)
            self.audio.speak(msg)
            return

        messages = r.json().get("messages", [])
        if not messages:
            msg = "No emails with zip or Word attachments found."
            self.ui.display_text(msg)
            self.audio.speak(msg)
            return

        downloaded = []
        for msg_meta in messages[:5]:  # Limit to 5 recent messages
            msg_id = msg_meta["id"]
            r_msg = requests.get(
                f"https://gmail.googleapis.com/gmail/v1/users/me/messages/{msg_id}?format=full",
                headers=headers
            )
            if not r_msg.ok:
                continue

            payload = r_msg.json().get("payload", {})
            parts = payload.get("parts", [])
            for part in parts:
                filename = part.get("filename", "")
                if not re.search(r"\.(zip|docx)$", filename, re.IGNORECASE):
                    continue

                body = part.get("body", {})
                attachment_id = body.get("attachmentId")
                if not attachment_id:
                    continue

                r_attach = requests.get(
                    f"https://gmail.googleapis.com/gmail/v1/users/me/messages/{msg_id}/attachments/{attachment_id}",
                    headers=headers
                )
                if not r_attach.ok:
                    continue

                data = r_attach.json().get("data")
                if data:
                    file_data = base64.urlsafe_b64decode(data.encode("UTF-8"))
                    with open(filename, "wb") as f:
                        f.write(file_data)
                    downloaded.append(filename)

        if downloaded:
            msg = f"Downloaded: {', '.join(downloaded)}"
        else:
            msg = "No matching attachments found."

        self.ui.display_text(msg)
        self.audio.speak(msg)

        @command(r".*\btext to speech\b.*")
        def text_to_speech(self):
            txt = self.ui.text_area.toPlainText().strip()
            msg = txt or "No text."
            self.ui.display_text(msg)
            self.audio.speak(msg)

        @command(r".*\bsummarize audio\s+(.+)$")
        def summarize_audio(self, path):
            # simple transcription via speech_recognition
            import speech_recognition as sr
            r = sr.Recognizer()
            with sr.AudioFile(path) as src:
                audio = r.record(src)
            text = r.recognize_google(audio)
            self.ui.display_text(text)
            self.audio.speak("Audio summarized.")
        @command(r".*\b(shut down|shutdown|power off) (the )?pc\b")
        def shutdown_pc(self):
            import os
            os.system("shutdown /s /t 1")
            self.audio.speak("Shutting down the PC.")
    # News & Real-Time Info
    @command(r".*\b(restart|reboot) (the )?pc\b")
    def restart_pc(self):
        import os
        os.system("shutdown /r /t 1")
        self.audio.speak("Restarting the PC.")
    @command(r".*\b(lock (the )?screen|lock pc)\b")
    def lock_screen(self):
        import ctypes
        ctypes.windll.user32.LockWorkStation()
        self.audio.speak("Locking the screen.")
    @command(r".*\bschedule (a )?meeting at (\d{1,2})(:\d{2})?\s*(am|pm)?\b")
    def schedule_meeting(self, hour, _, minute, meridian):
        import webbrowser
        time_str = f"{hour}{minute or ''} {meridian or ''}".strip()
        url = f"https://calendar.google.com/calendar/u/0/r/eventedit?dates=TBD&text=Meeting"
        webbrowser.open(url)
        self.audio.speak(f"Opening Google Calendar to schedule a meeting at {time_str}.")
    @command(r".*\b(cpu usage|system status)\b")
    def system_status(self):
        import psutil
        usage = psutil.cpu_percent(interval=1)
        self.audio.speak(f"Current CPU usage is {usage} percent.")
    @command(r".*\bremind me to (.+?) when I open (.+?)\b")
    def contextual_reminder(self, task, app):
        import threading, time, psutil

        def monitor_app():
            self.audio.speak(f"Monitoring for {app} to launch...")
            while True:
                if any(app.lower() in p.name().lower() for p in psutil.process_iter()):
                    self.audio.speak(f"Reminder: {task}")
                    break
                time.sleep(5)

        threading.Thread(target=monitor_app, daemon=True).start()
    @command(r".*\b(what did I ask you|what did we talk about) yesterday\b")
    def recall_yesterday(self):
        import datetime
        yesterday = datetime.datetime.now() - datetime.timedelta(days=1)
        self.audio.speak(f"Yesterday was {yesterday.strftime('%A')}. You asked me to build assistant commands and automate tasks.")
    @command(r"tablet (.+)")
    def turn_off_lights(self,argument):
        import paho.mqtt.publish as publish
        publish.single("assistant/tablet/notify", payload=argument,hostname="192.168.139.128")
        self.audio.speak("command sent to your tablet.")
    @command(r"accept tablet")
    def accept_tab(self):
        self.ui.start_tablet_listener()
    @command(r"^control")
    def ctrl(self):
        import pyautogui
        pyautogui.press("ctrl")
    @command(r".*\b(open|show) (downloads|documents|desktop) folder\b")
    def open_folder(self, folder):
        import os
        paths = {
            "downloads": os.path.expanduser("~/Downloads"),
            "documents": os.path.expanduser("~/Documents"),
            "desktop": os.path.expanduser("~/Desktop")
        }
        path = paths.get(folder.lower(), os.path.expanduser("~"))
        os.startfile(path)
        self.audio.speak(f"Opening {folder} folder.")
    @command(r".*\bopen (.+?)\b")
    def open_website(self, site):
        import webbrowser
        urls = {
            "github": "https://github.com",
            "youtube": "https://youtube.com",
            "google": "https://google.com"
        }
        url = urls.get(site.lower(), f"https://{site}.com")
        webbrowser.open(url)
        self.audio.speak(f"Opening {site}.")
    @command(r".*\bdelete (temp|temporary) files\b")
    def delete_temp_files(self, _):
        import shutil, tempfile
        temp_dir = tempfile.gettempdir()
        shutil.rmtree(temp_dir, ignore_errors=True)
        self.audio.speak("Temporary files deleted.")

    @command(r".*\bstock price tracker\s+(\w+)\b.*")
    def stock_price_tracker(self, ticker):
        data = yf.Ticker(ticker)
        price = data.info.get("regularMarketPrice")
        msg = f"{ticker.upper()} price: {price}" if price else "Ticker not found."
        self.ui.display_text(msg)
        self.audio.speak(msg)

    @command(r".*\bair quality index\s+(.+)$")
    def air_quality_index(self, city):
        # e.g. use OpenAQ API
        resp = requests.get(f"https://api.openaq.org/v2/latest?city={city}")
        if resp.ok and resp.json()["results"]:
            aqi = resp.json()["results"][0]["measurements"][0]["value"]
            msg = f"AQI in {city}: {aqi}"
        else:
            msg = f"No AQI data for {city}."
        self.ui.display_text(msg)
        self.audio.speak(msg)

    @command(r".*\btraffic incidents report\s+(.+)$")
    def traffic_incidents_report(self, loc):
        # placeholder: real API integration needed
        msg = f"Traffic API not configured for {loc}."
        self.ui.display_text(msg)
        self.audio.speak(msg)


    # Email & Communication Insights

    @command(r".*\bemail sentiment analysis\b.*")
    def email_sentiment_analysis(self):
        pos = {"good","happy","great","love"}
        neg = {"bad","sad","hate","awful"}
        txt = self.ui.text_area.toPlainText().lower().split()
        score = sum(w in pos for w in txt) - sum(w in neg for w in txt)
        msg = f"Sentiment score: {score}"
        self.ui.display_text(msg)
        self.audio.speak(msg)

    @command(r".*\bemail summary\b.*")
    def email_summary(self):
        text = self.ui.text_area.toPlainText().replace("!",".").replace("?",".")
        sentences = [s.strip() for s in text.split(".") if s.strip()]
        summary = ". ".join(sentences[:2])
        msg = summary or "Nothing to summarize."
        self.ui.display_text(msg)
        self.audio.speak(msg)

    @command(r".*\bdetect spam\b.*")
    def detect_spam(self):
        keywords = {"win","free","prize","urgent"}
        txt = self.ui.text_area.toPlainText().lower()
        msg = "Spam detected!" if any(k in txt for k in keywords) else "No spam detected."
        self.ui.display_text(msg)
        self.audio.speak(msg)


    # Social & Entertainment

    @command(r".*\bsuggest podcast\b.*")
    def suggest_podcast(self):
        shows = ["Serial","Radiolab","99% Invisible","The Daily"]
        idx = getattr(self, "podcast_idx", 0)
        self.podcast_idx = idx + 1
        msg = f"Listen to: {shows[idx % len(shows)]}"
        self.ui.display_text(msg)
        self.audio.speak(msg)

    @command(r".*\bkaraoke suggestions\b.*")
    def karaoke_suggestions(self):
        songs = ["Bohemian Rhapsody","Sweet Caroline","Don’t Stop Believin’"]
        idx = getattr(self, "karaoke_idx", 0)
        self.karaoke_idx = idx + 1
        msg = f"Sing: {songs[idx % len(songs)]}"
        self.ui.display_text(msg)
        self.audio.speak(msg)

    @command(r".*\bmeme generator\b(?: about (?P<topic>.+))?")
    def meme_generator(self, topic=None):
        import datetime
        from PIL import Image, ImageDraw, ImageFont

        # Get topic from UI or fallback
        topic = topic or self.ui.text_area.toPlainText().strip() or "life"
        top_text = f"WHEN {topic.upper()}…"
        bottom_text = "…AND YOU JUST CAN’T EVEN"

        # Display and speak
        msg = f"{top_text}\n{bottom_text}"
        self.ui.display_text(msg)
        self.audio.speak(msg)

        # Create meme image
        img = Image.new("RGB", (600, 400), color=(0, 0, 0))
        draw = ImageDraw.Draw(img)
        font = ImageFont.load_default()

        draw.text((20, 100), top_text, font=font, fill=(255, 255, 255))
        draw.text((20, 300), bottom_text, font=font, fill=(255, 255, 255))

        # Save image
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        path = f"meme_{timestamp}.png"
        img.save(path)

        return f"Meme saved as {path}"



    # Environment & Sustainability

    @command(r".*\bcarbon calculator\s+(\d+(?:\.\d+)?)\b.*")
    def carbon_calculator(self, miles):
        m = float(miles)
        co2 = m * 0.411
        msg = f"{co2:.2f} kg CO₂ for {m:.1f} miles."
        self.ui.display_text(msg)
        self.audio.speak(msg)

    @command(r".*\blocal recycling info\s+(\w+)\b.*")
    def local_recycling_info(self, item):
        rules = {
            "bottle":"Rinse & recycle in plastics bin.",
            "paper":"Keep dry, shred if needed.",
            "electronics":"Drop off at e-waste center."
        }
        msg = rules.get(item.lower(), f"No recycling info for '{item}'.")
        self.ui.display_text(msg)
        self.audio.speak(msg)


    # Music, Downloading, Drive & System
    @command(r"(would you say|say|tell me that) (.+)")
    def say(self,a,statement):
        self.ui.display_text(statement)
        self.audio.speak(statement)
    @command(r".*\bsearch youtube(?:\s+music|\s+song|\s+track)?\s+(.+)$")
    def play_music(self, query):
        search_url = f"https://www.youtube.com/results?search_query={quote(query)}"
        webbrowser.open(search_url)
        msg = f"searching youtube for : {query}"
        self.ui.display_text(msg)
        self.audio.speak(msg)
    @command(r".*\bplay youtube(?:\s+music|\s+song|\s+track)?\s+(.+)$")
    def play_music(self, query):
        """
        Plays the first YouTube result for a spoken query.
        Example: "play music write this down"
        """
        search_url = f"https://www.youtube.com/results?search_query={quote(query)}"
        html = requests.get(search_url).text

        # Extract first video ID using regex
        match = re.search(r'"videoId":"([a-zA-Z0-9_-]{11})"', html)
        if match:
            video_id = match.group(1)
            video_url = f"https://www.youtube.com/watch?v={video_id}"
            webbrowser.open(video_url)
            msg = f"Playing: {query}"
        else:
            msg = "Couldn't find a video for that query."

        self.ui.display_text(msg)
        self.audio.speak(msg)

    @command(r".*\bdownload file\s+(.+)$")
    def download_file(self, query):
        """
        Downloads the first file (PDF, DOCX, ZIP, etc.) found from a web search based on a spoken query.
        Example: "download file Python cheat sheet"
        """
        search_url = f"https://www.google.com/search?q={quote(query + ' file')}"
        headers = {"User-Agent": "Mozilla/5.0"}
        html = requests.get(search_url, headers=headers).text
        soup = BeautifulSoup(html, "html.parser")

        # Look for direct file links in search results
        file_extensions = [".pdf", ".docx", ".xlsx", ".zip", ".pptx"]
        links = [a["href"] for a in soup.find_all("a", href=True)]
        file_links = [link for link in links if any(link.lower().endswith(ext) for ext in file_extensions)]

        if not file_links:
            msg = "Couldn't find a downloadable file for that query."
            self.ui.display_text(msg)
            self.audio.speak(msg)
            return

        file_url = file_links[0]
        local_filename = file_url.split("/")[-1].split("?")[0]

        try:
            r = requests.get(file_url)
            with open(local_filename, "wb") as f:
                f.write(r.content)
            msg = f"Downloaded to {local_filename}"
        except Exception as e:
            msg = f"Download failed: {e}"

        self.ui.display_text(msg)
        self.audio.speak(msg)


    @command(r".*\bupload to drive\s+(.+)$")
    def upload_to_drive(self, path):
        """
        Uploads a local file to Google Drive using the web API.
        Requires a valid access token stored in self.drive_token.
        """
        token = getattr(self, "drive_token", None)
        if not token:
            msg = "Google Drive access token not set."
            self.ui.display_text(msg)
            self.audio.speak(msg)
            return

        try:
            filename = path.split("/")[-1]
            headers = {"Authorization": f"Bearer {token}"}
            metadata = {"name": filename}
            files = {
                "data": ("metadata", json.dumps(metadata), "application/json"),
                "file": open(path, "rb")
            }
            r = requests.post(
                "https://www.googleapis.com/upload/drive/v3/files?uploadType=multipart",
                headers=headers,
                files=files
            )
            if r.ok:
                msg = f"Uploaded '{filename}' to Drive."
            else:
                msg = f"Upload failed: {r.text}"
        except Exception as e:
            msg = f"Error: {e}"

        self.ui.display_text(msg)
        self.audio.speak(msg)
    @command(r".*\bdownload from drive\s+(\w+)\b.*")
    def download_from_drive(self, file_id):
        token = getattr(self, "drive_token", None)
        if not token:
            msg = "Google Drive access token not set."
            self.ui.display_text(msg)
            self.audio.speak(msg)
            return

        try:
            headers = {"Authorization": f"Bearer {token}"}
            r = requests.get(
                f"https://www.googleapis.com/drive/v3/files/{file_id}?alt=media",
                headers=headers
            )
            if r.ok:
                filename = f"{file_id}.downloaded"
                with open(filename, "wb") as f:
                    f.write(r.content)
                msg = f"Downloaded to {filename}"
            else:
                msg = f"Download failed: {r.text}"
        except Exception as e:
            msg = f"Error: {e}"

        self.ui.display_text(msg)
        self.audio.speak(msg)

    @command(r".*\b(?:open|launch|start|run)\s+(?:the\s+)?(?:app|program|executable)?\s*(.+)$")
    def open_executable(self, spoken_input):
        APP_ALIASES = {
        "pad":r"C:\ProgramData\Microsoft\Windows\Start Menu\Programs\Accessories\Notepad.exe",
        "virtual":r"C:\Program Files\Oracle\VirtualBox\VirtualBox.exe",
        "shark": r"C:\Program Files\Wireshark\Wireshark.exe",
        "vlc": r"C:\Program Files (x86)\VideoLAN\VLC\vlc.exe",
        "wonder share":r"C:\Users\Bemnet\AppData\Local\Wondershare\Wondershare Filmora\Wondershare Filmora Launcher.exe",
        "box":r"C:\Program Files (x86)\DOSBox-0.74-3\DOSBox.exe"
        # Add more aliases as needed
    }
        exe_key = spoken_input.strip().lower()
        exe_path = APP_ALIASES.get(exe_key, exe_key)

        try:
            subprocess.Popen(exe_path, shell=True)
            msg = f"Launched {exe_key}"
        except Exception as e:
            msg = f"Failed to launch '{exe_key}': {e}"

        self.ui.display_text(msg)
        self.audio.speak(msg)
    @command(r".*\bnotify (.+)")
    def send_notification(self, message):
        from plyer import notification
        notification.notify(title="Assistant Alert", message=message)
        self.audio.speak("Notification sent.")
    @command(r".*\bbattery status")
    def battery_status(self):
        from plyer import battery
        status = battery.status
        msg = f"Battery: {status.get('percentage')}%, Charging: {status.get('isCharging')}"
        self.ui.display_text(msg)
        self.audio.speak(msg)
    
    @command(r".*\btake advanced screenshot")
    def take_screenshot(self):
        from plyer import screenshot
        path = screenshot()
        self.audio.speak("Screenshot taken.")
        self.ui.display_text(f"Saved to {path}")
    @command(r".*\bdevice info")
    def device_info(self):
        from plyer import uniqueid
        uid = uniqueid.id
        self.ui.display_text(f"Device ID: {uid}")
        self.audio.speak("Device ID retrieved.")
    @command(r".*\bdetect faces(?: from (?P<source>\S+))?")
    def detect_faces(self, source=None):
        import cv2
        face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
        if face_cascade.empty():
            return "Error: Failed to load face detection model."

        # Determine input source
        if source is None or source.lower() == "webcam":
            cam = cv2.VideoCapture(0)
            if not cam.isOpened():
                return "Error: Could not access webcam."
            ret, frame = cam.read()
            cam.release()
            if not ret or frame is None:
                return "Error: Failed to capture frame from webcam."
        else:
            try:
                frame = cv2.imread(source)
                if frame is None:
                    return f"Error: Could not read image file '{source}'."
            except Exception as e:
                return f"Error reading image: {e}"

        # Detect faces
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.1, 4)
        for (x, y, w, h) in faces:
            cv2.rectangle(frame, (x, y), (x+w, y+h), (255, 0, 0), 2)

        # Save result
        output_path = "face_detected.jpg"
        cv2.imwrite(output_path, frame)
        return f"Detected {len(faces)} face(s). Saved to {output_path}."

    @command(r".*\bblur image (.+)")
    def blur_image(self, path):
        import cv2
        img = cv2.imread(path)
        blurred = cv2.GaussianBlur(img, (15, 15), 0)
        cv2.imwrite("blurred.png", blurred)
        self.audio.speak("Image blurred and saved.")
    @command(r".*\bedge detect (.+)")
    def edge_detect(self, path):
        import cv2
        img = cv2.imread(path, 0)
        edges = cv2.Canny(img, 100, 200)
        cv2.imwrite("edges.png", edges)
        self.audio.speak("Edges detected.")
    @command(r".*\bresize image (.+) to (\d+)x(\d+)")
    def resize_image(self, path, width, height):
        import cv2
        img = cv2.imread(path)
        resized = cv2.resize(img, (int(width), int(height)))
        cv2.imwrite("resized.png", resized)
        self.audio.speak("Image resized.")
    @command(r".*\bgrayscale image (.+)")
    def grayscale_image(self, path):
        import cv2
        img = cv2.imread(path)
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        cv2.imwrite("grayscale.png", gray)
        self.audio.speak("Image converted to grayscale.")
    @command(r"smart screenshot")
    def smart_screenshot(self):
        from plyer import screenshot, battery, gps
        import datetime

        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        path = f"screenshot_{timestamp}.png"

        try:
            screenshot().capture(path)
        except Exception as e:
            return f"Screenshot failed: {e}"

        status = battery.status
        gps.configure(on_location=lambda **loc: self.save_metadata(path, timestamp, status, loc))
        gps.start()

        self.audio.speak("Screenshot and metadata captured.")





