"""Translate With Me Bot (@Translatewithme_bot, 2021, cleaned up in 2026).

Send "/<language code> <text>", for example "/ru Hi", and the bot replies
with the translation as text and, when possible, as a voice message.
The interface works in Uzbek, English and Russian.
"""
import asyncio
import io
import logging
import os
import re
import sqlite3
from pathlib import Path

import googletrans
from dotenv import load_dotenv
from googletrans import Translator
from gtts import gTTS
from gtts.lang import tts_langs
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup
from telegram.error import TelegramError
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    MessageHandler,
    filters,
)

load_dotenv()
logging.basicConfig(
    format="%(asctime)s %(levelname)s %(name)s: %(message)s", level=logging.INFO
)
logging.getLogger("httpx").setLevel(logging.WARNING)
log = logging.getLogger(__name__)

ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))  # your own Telegram user id
DB_PATH = os.getenv("DB_PATH", "chats.db")
TELEGRAM_LIMIT = 4096

CONFIRM_KEYBOARD = InlineKeyboardMarkup(
    [[
        InlineKeyboardButton("Jo'natish", callback_data="broadcast:send"),
        InlineKeyboardButton("Bekor qilish", callback_data="broadcast:cancel"),
    ]]
)
MEDIA_PREFIX = {"rbr": "photo", "rbv": "video", "rba": "audio"}

CHAT_WORD = "users"
LIST_BUTTON = "Show users"
ADMIN_KEYBOARD = ReplyKeyboardMarkup(
    [["Information"], ["Statistics"], [LIST_BUTTON], ["⬅️Back"]], resize_keyboard=True
)


# ---------------------------------------------------------------------------
# Storage: every chat that talks to the bot, so the admin can see stats and
# send announcements. INSERT OR IGNORE keeps one row per chat.
# ---------------------------------------------------------------------------
def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            "CREATE TABLE IF NOT EXISTS chats ("
            "chat_id INTEGER PRIMARY KEY, name TEXT, username TEXT)"
        )


def save_chat(chat_id, name, username):
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            "INSERT OR IGNORE INTO chats VALUES (?, ?, ?)", (chat_id, name, username)
        )


def all_chats():
    with sqlite3.connect(DB_PATH) as conn:
        return conn.execute(
            "SELECT chat_id, name, username FROM chats ORDER BY chat_id"
        ).fetchall()


def is_admin(update):
    user = update.effective_user
    return user is not None and user.id == ADMIN_ID


async def send_long(message, text):
    """Telegram rejects messages over 4096 characters, so send them in parts."""
    for start in range(0, len(text), TELEGRAM_LIMIT):
        await message.reply_text(text[start:start + TELEGRAM_LIMIT])


# ---------------------------------------------------------------------------
# Admin panel: statistics, list of chats, and broadcasts.
#   rbt <text>                  -> broadcast a text message
#   photo/video/audio with caption "rbr|rbv|rba <caption>" -> broadcast media
# The bot shows a preview with "Jo'natish" (send) / "Bekor qilish" (cancel).
# ---------------------------------------------------------------------------
async def send_content(bot, chat_id, kind, payload, caption=None, reply_markup=None):
    if kind == "text":
        await bot.send_message(chat_id, payload, reply_markup=reply_markup)
    elif kind == "photo":
        await bot.send_photo(chat_id, payload, caption=caption, reply_markup=reply_markup)
    elif kind == "video":
        await bot.send_video(chat_id, payload, caption=caption, reply_markup=reply_markup)
    elif kind == "audio":
        await bot.send_audio(chat_id, payload, caption=caption, reply_markup=reply_markup)


async def handle_admin_text(update, context):
    """Handle admin buttons. Returns True if the message was an admin command."""
    if not is_admin(update) or update.effective_chat.type != "private":
        return False
    text = update.message.text
    if text == "Statistics":
        await update.message.reply_text(
            f"📈Statistics:\n\nNumber of {CHAT_WORD} - {len(all_chats())}",
            reply_markup=ADMIN_KEYBOARD,
        )
    elif text == LIST_BUTTON:
        lines = [
            f"{chat_id} | {name or '-'} | {'@' + username if username else '-'}"
            for chat_id, name, username in all_chats()
        ]
        await send_long(update.message, "\n".join(lines) or "Empty")
    elif text.startswith("rbt "):
        context.bot_data["broadcast"] = ("text", text[4:], None)
        await update.message.reply_text(text[4:], reply_markup=CONFIRM_KEYBOARD)
    else:
        return False
    return True


async def admin_media(update, context):
    """Admin sends media with a rbr/rbv/rba caption to prepare a broadcast."""
    message = update.message
    caption = message.caption or ""
    kind = MEDIA_PREFIX.get(caption[:3])
    file_id = None
    if kind == "photo" and message.photo:
        file_id = message.photo[-1].file_id
    elif kind == "video" and message.video:
        file_id = message.video.file_id
    elif kind == "audio" and message.audio:
        file_id = message.audio.file_id

    if is_admin(update) and file_id:
        context.bot_data["broadcast"] = (kind, file_id, caption[4:])
        await send_content(
            context.bot, message.chat_id, kind, file_id, caption[4:], CONFIRM_KEYBOARD
        )
        return True
    return False


async def broadcast_button(update, context):
    query = update.callback_query
    await query.answer()
    if not is_admin(update):
        return
    await query.message.delete()
    pending = context.bot_data.pop("broadcast", None)
    if query.data == "broadcast:cancel" or pending is None:
        await context.bot.send_message(ADMIN_ID, "⬅️Back", reply_markup=ADMIN_KEYBOARD)
        return

    kind, payload, caption = pending
    sent = failed = 0
    for chat_id, _, _ in all_chats():
        try:
            await send_content(context.bot, chat_id, kind, payload, caption)
            sent += 1
        except TelegramError as error:
            failed += 1
            log.warning("Could not send to %s: %s", chat_id, error)
        await asyncio.sleep(0.05)  # stay under Telegram's flood limits
    await context.bot.send_message(
        ADMIN_ID, f"✅ Sent: {sent}\n❌ Failed: {failed}", reply_markup=ADMIN_KEYBOARD
    )


async def developer(update, context):
    await update.message.reply_text("👨‍💻: @bobur_khamzayev")


# ---------------------------------------------------------------------------
# Bot logic
# ---------------------------------------------------------------------------
HERE = Path(__file__).parent
USER_KEYBOARD = ReplyKeyboardMarkup([["⬅️Back"], ["Information"]], resize_keyboard=True)
CODES_LINK = "https://telegra.ph/Translatewithme-bot-information-01-19"
MAX_LENGTH = 4090
CAPTION_LIMIT = 1024
# Two-letter shortcuts for languages whose codes are longer.
ALIASES = {"ce": "ceb", "zc": "zh-cn", "zt": "zh-tw", "hw": "haw", "hn": "hmn"}
COMMAND = re.compile(r"^/([a-z]{2})(?:@\w+)?\s+(.+)$", re.DOTALL | re.IGNORECASE)
TTS_LANGS = {code.lower() for code in tts_langs()}

TEXTS = {
    "en": {
        "choose": "Hi {name}, choose your language",
        "set": "Language has been set. Please press the <<Information>> button "
               "to learn how to use the bot.\n\n/set_lang = to reset language",
        "info": "To use the bot, please follow this format:\n\n"
                "/language_code text to translate\n\nE.g.: /ru Hi\n\n"
                f"You can find language codes here: {CODES_LINK}\n"
                "Creator: @bobur_khamzayev",
        "unknown": "Sorry, I don't understand your message, please press <<Information>> button",
        "too_long": f"Sorry, the text must be shorter than {MAX_LENGTH} characters.",
        "error": "Sorry, the translation service is not available right now. Please try again later.",
    },
    "uz": {
        "choose": "Salom {name}, tilni tanlang",
        "set": "Til o'rnatildi. Botdan qanday foydalanishni bilish uchun iltimos, "
               "<<Information>> tugmasini bosing\n\n/set_lang = tilni qayta sozlash uchun",
        "info": "Botdan foydalanish uchun quyidagi formatda yozing:\n\n"
                "/til_kodi tarjima qilinadigan matn\n\nMasalan: /en Salom\n\n"
                f"Til kodlarini shu yerdan topasiz: {CODES_LINK}\n"
                "Yaratuvchi: @bobur_khamzayev",
        "unknown": "Kechirasiz, men sizning xabaringizni tushunmayapman, iltimos <<Information>> tugmasini bosing",
        "too_long": f"Kechirasiz, matndagi belgilar soni {MAX_LENGTH} tadan oshmasligi kerak.",
        "error": "Kechirasiz, tarjima xizmati hozir ishlamayapti. Keyinroq urinib ko'ring.",
    },
    "ru": {
        "choose": "Привет {name}, выберите язык",
        "set": "Язык установлен. Пожалуйста, нажмите кнопку <<Information>>, "
               "чтобы узнать, как пользоваться ботом\n\n/set_lang = для сброса языка",
        "info": "Чтобы пользоваться ботом, пишите в таком формате:\n\n"
                "/код_языка текст для перевода\n\nНапример: /en Привет\n\n"
                f"Коды языков можно найти здесь: {CODES_LINK}\n"
                "Создатель: @bobur_khamzayev",
        "unknown": "Извините, я не понимаю ваше сообщение, нажмите кнопку <<Information>>",
        "too_long": f"Извините, текст должен быть короче {MAX_LENGTH} символов.",
        "error": "Извините, сервис перевода сейчас недоступен. Попробуйте позже.",
    },
}
LANG_BUTTONS = [("uz", "🇺🇿Uzbek🇺🇿"), ("en", "🇬🇧English🇬🇧"), ("ru", "🇷🇺Russian🇷🇺")]


def user_lang(update, context):
    """Each user has their own interface language (default: their Telegram language)."""
    if "lang" not in context.user_data:
        code = (update.effective_user.language_code or "en")[:2]
        context.user_data["lang"] = code if code in TEXTS else "en"
    return context.user_data["lang"]


def t(update, context, key, **kwargs):
    return TEXTS[user_lang(update, context)][key].format(**kwargs)


def language_keyboard(selected=None):
    return InlineKeyboardMarkup([[
        InlineKeyboardButton(label + ("✅" if code == selected else ""), callback_data=f"lang:{code}")
        for code, label in LANG_BUTTONS
    ]])


def keyboard_for(update):
    return ADMIN_KEYBOARD if is_admin(update) else USER_KEYBOARD


def parse_command(text):
    """'/ru Hello' -> ('ru', 'Hello'); returns None if it is not a translation command."""
    match = COMMAND.match(text.strip())
    if not match:
        return None
    code = match.group(1).lower()
    code = ALIASES.get(code, code)
    if code not in googletrans.LANGUAGES:
        return None
    return code, match.group(2).strip()


def text_to_speech(text, lang):
    """Return an MP3 in memory, or None if gTTS does not support the language."""
    if lang not in TTS_LANGS:
        return None
    buffer = io.BytesIO()
    gTTS(text=text, lang=lang, slow=False).write_to_fp(buffer)
    buffer.seek(0)
    return buffer


async def start(update, context):
    user = update.effective_user
    save_chat(user.id, user.first_name, user.username)
    await update.message.reply_text(
        t(update, context, "choose", name=user.first_name),
        reply_markup=language_keyboard(),
    )


async def set_lang(update, context):
    await update.message.reply_text(
        t(update, context, "choose", name=update.effective_user.first_name),
        reply_markup=language_keyboard(user_lang(update, context)),
    )


async def language_button(update, context):
    query = update.callback_query
    await query.answer()
    context.user_data["lang"] = query.data.split(":", 1)[1]
    await query.message.edit_text(
        t(update, context, "set"), reply_markup=language_keyboard(context.user_data["lang"])
    )


async def send_information(update, context):
    lang = user_lang(update, context)
    picture = HERE / f"{lang}.jpg"  # optional screenshots: en.jpg, uz.jpg, ru.jpg
    if picture.exists():
        with picture.open("rb") as photo:
            await update.message.reply_photo(
                photo, caption=t(update, context, "info"), reply_markup=keyboard_for(update)
            )
    else:
        await update.message.reply_text(
            t(update, context, "info"), reply_markup=keyboard_for(update)
        )


async def translate(update, context, code, text):
    if len(text) > MAX_LENGTH:
        await update.message.reply_text(t(update, context, "too_long"))
        return
    try:
        async with Translator() as translator:
            result = await translator.translate(text, dest=code)
    except Exception as error:  # the free Google Translate endpoint can fail
        log.warning("Translation failed: %s", error)
        await update.message.reply_text(t(update, context, "error"))
        return

    answer = f"{result.text}\n\n© @Translatewithme_bot"
    try:
        audio = await asyncio.to_thread(text_to_speech, result.text, code)
    except Exception as error:
        log.warning("Text-to-speech failed: %s", error)
        audio = None

    if audio and len(answer) <= CAPTION_LIMIT:
        await update.message.reply_audio(audio, filename="translation.mp3", caption=answer)
    else:
        await send_long(update.message, answer)
        if audio:
            await update.message.reply_audio(audio, filename="translation.mp3")


async def on_text(update, context):
    user = update.effective_user
    save_chat(user.id, user.first_name, user.username)
    text = update.message.text
    if text == "⬅️Back":
        if is_admin(update):
            await update.message.reply_text("Welcome back, Bobur", reply_markup=ADMIN_KEYBOARD)
        else:
            await update.message.reply_text("⬅️Back", reply_markup=USER_KEYBOARD)
    elif text == "Information":
        await send_information(update, context)
    elif await handle_admin_text(update, context):
        return
    else:
        await update.message.reply_text(t(update, context, "unknown"))


async def on_command(update, context):
    """Every command that is not /start, /set_lang or /developer: '/ru Hi'."""
    parsed = parse_command(update.message.text)
    if parsed is None:
        await update.message.reply_text(t(update, context, "unknown"))
        return
    await translate(update, context, *parsed)


async def on_media(update, context):
    if not await admin_media(update, context):
        await update.message.reply_text(t(update, context, "unknown"))


def main():
    token = os.getenv("BOT_TOKEN")
    if not token:
        raise SystemExit("Set BOT_TOKEN in a .env file (see .env.example).")
    init_db()

    app = Application.builder().token(token).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("set_lang", set_lang))
    app.add_handler(CommandHandler("developer", developer))
    app.add_handler(CallbackQueryHandler(language_button, pattern="^lang:"))
    app.add_handler(CallbackQueryHandler(broadcast_button, pattern="^broadcast:"))
    app.add_handler(MessageHandler(filters.COMMAND, on_command))
    app.add_handler(MessageHandler(filters.TEXT, on_text))
    app.add_handler(MessageHandler(filters.PHOTO | filters.VIDEO | filters.AUDIO, on_media))
    app.run_polling()


if __name__ == "__main__":
    main()
