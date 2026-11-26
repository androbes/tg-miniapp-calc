# tg-miniapp-calc

Telegram Mini App template: a calculator page (`index.html`) plus a tiny bot (`bot.py`) that opens it.

- `index.html` — static page, no build step. Uses `telegram-web-app.js` for theme colours, haptics and the MainButton; also works in a plain browser.
- `bot.py` — stdlib only. Sets the chat menu button to the app, shows a keyboard button on `/start`, and replies with the result the app sends via `Telegram.WebApp.sendData` (works only when the app is opened from the keyboard button).

## Run

1. Host `index.html` on any static HTTPS host (GitHub Pages here) and put its URL into `config.json` → `url`.
2. Token into the Keychain: `security add-generic-password -a "$USER" -s miniapp-telegram-token -w`
3. `python3 bot.py`, then send `/start` to the bot.

## life/

Check-in Mini App for the Life HQ bot (morning, evening, week). The page holds no data: the bot passes the
current state in the URL hash (base64url JSON) and the app sends answers back with `Telegram.WebApp.sendData`.
