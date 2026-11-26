"""Mini App template bot: opens the calculator and echoes the result it sends back.

Stdlib only, long polling. The token lives in the macOS Keychain
(service `miniapp-telegram-token`), the Mini App URL in config.json.

- The menu button next to the input field opens the calculator.
- /start shows a keyboard button that opens it too; only an app opened from that
  keyboard button can send data back (Telegram.WebApp.sendData), and the bot
  answers with the result.
"""
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
URL = json.loads((HERE / "config.json").read_text())["url"]
if not URL.startswith("https://"):
    sys.exit("config.json: url must be the https:// address of index.html")

TOKEN = subprocess.run(["security", "find-generic-password", "-a", os.environ.get("USER", ""),
                        "-s", "miniapp-telegram-token", "-w"], capture_output=True, text=True).stdout.strip()
if not TOKEN:
    sys.exit('No token. Run: security add-generic-password -a "$USER" -s miniapp-telegram-token -w')
API = f"https://api.telegram.org/bot{TOKEN}/"


def call(method, **params):
    req = urllib.request.Request(API + method, data=json.dumps(params).encode(),
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=70) as resp:
            res = json.load(resp)
    except urllib.error.HTTPError as e:
        res = json.load(e)
    if not res.get("ok"):
        raise RuntimeError(f"{method}: {res.get('description')}")
    return res["result"]


KEYBOARD = {"keyboard": [[{"text": "🧮 Калькулятор", "web_app": {"url": URL}}]],
            "resize_keyboard": True, "is_persistent": True}


def on_message(msg):
    chat = msg["chat"]["id"]
    if "web_app_data" in msg:
        result = msg["web_app_data"]["data"][:100]
        call("sendMessage", chat_id=chat, text=f"Результат: {result}", reply_markup=KEYBOARD)
    elif msg.get("text", "").startswith("/start"):
        call("sendMessage", chat_id=chat, reply_markup=KEYBOARD,
             text="Калькулятор открывается кнопкой внизу или в меню слева от поля ввода. "
                  "Нажми «Отправить» в калькуляторе, и результат придёт сюда.")


def main():
    me = call("getMe")
    call("setChatMenuButton", menu_button={"type": "web_app", "text": "Калькулятор", "web_app": {"url": URL}})
    print(f"running as @{me['username']}, app: {URL}", flush=True)
    offset = 0
    while True:
        try:
            updates = call("getUpdates", offset=offset, timeout=50, allowed_updates=["message"])
        except Exception as e:  # network hiccups: wait and retry
            print("getUpdates failed:", e, flush=True)
            time.sleep(3)
            continue
        for upd in updates:
            offset = upd["update_id"] + 1
            try:
                if "message" in upd:
                    on_message(upd["message"])
            except Exception as e:
                print("handler failed:", e, flush=True)


if __name__ == "__main__":
    main()
