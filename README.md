# Translate With Me Bot (@Translatewithme_bot)

A Telegram bot that translates text into 100+ languages and reads the translation aloud. I built it in 2021.

## What it does

```
/ru Hello, how are you?
/uz Good morning
/zc I love programming        (zc = Chinese Simplified)
```

The bot replies with the translation and, for languages that Google Text-to-Speech supports, a voice message.

- **Interface languages:** Uzbek, English and Russian. Each user picks their own with `/set_lang`.
- **Shortcuts for long language codes:** `zc` (zh-cn), `zt` (zh-tw), `ce` (ceb), `hw` (haw), `hn` (hmn).
- **Optional screenshots:** put `en.jpg`, `uz.jpg` and `ru.jpg` next to `bot.py`, and the Information button will show them.

## 2026 cleanup

- **All users shared one language setting** (a global variable), so one person's choice changed it for everyone. It is now stored per user.
- **`slow='False'` is a non-empty string, which Python treats as True,** so every voice message was slow. Fixed.
- **The language shortcuts never worked,** because the code checked the code before converting the shortcut.
- **Voice messages are made in memory** instead of a shared ` .mp3` file. Long translations no longer break the 1024-character caption limit.
- **The interface texts are written by hand** instead of being machine-translated on every message.
- **Updated** to python-telegram-bot v22 and the async googletrans 4. If the free translation service fails, the bot apologises instead of crashing.

## Run it yourself

Requires Python 3.10 or newer.

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env               # add your bot token from @BotFather and your Telegram ID
python bot.py
```

Run the tests with `pip install -r requirements-dev.txt` and then `pytest`.

## Admin panel

As the owner (`ADMIN_ID` in `.env`), I get extra buttons in a private chat with the bot:

- **Statistics:** how many users use the bot
- **Show users:** the full list
- **Broadcast:** `rbt <text>` sends a message to everyone. Photos, videos and audio work too, with the captions `rbr`, `rbv` or `rba`. The bot shows a preview first, with **Jo'natish** (send) and **Bekor qilish** (cancel) buttons.

## Author

Bobur Khamzaev · Telegram [@bobur_khamzayev](https://t.me/bobur_khamzayev) · MIT License
