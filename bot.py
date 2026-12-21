import os
import asyncio

from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

import yt_dlp


def download_video(url: str) -> str:
    os.makedirs("downloads", exist_ok=True)

    ydl_opts = {
        "outtmpl": "downloads/%(id)s.%(ext)s",
        "format": "best[ext=mp4]/best",
        "noplaylist": True,
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        return ydl.prepare_filename(info)


async def start_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    if update.message:
        await update.message.reply_text(
            "مرحباً بك! 👋\nأرسل رابط الفيديو لتحميله."
        )


async def handle_message(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    if not update.message or not update.message.text:
        return

    url = update.message.text.strip()

    if not url.startswith(("https://", "http://")):
        await update.message.reply_text(
            "يرجى إرسال رابط صحيح."
        )
        return

    status_msg = await update.message.reply_text(
        "⏳ جاري تحميل الفيديو..."
    )

    file_path = None

    try:
        file_path = await asyncio.to_thread(
            download_video, url
        )

        if not os.path.exists(file_path):
            raise FileNotFoundError("ملف الفيديو غير موجود.")

        with open(file_path, "rb") as video:
            await update.message.reply_video(
                video=video,
                caption="✅ تم تحميل الفيديو بنجاح"
            )

    except Exception:
        await update.message.reply_text(
            "❌ تعذر تحميل الفيديو أو إرساله. "
            "تأكد من الرابط وحاول مرة أخرى."
        )

    finally:
        if file_path and os.path.exists(file_path):
            os.remove(file_path)

        try:
            await status_msg.delete()
        except Exception:
            pass


def main():

    bot_token = os.environ.get("7077951327:AAH2FUQUHGusd_FVkkOWJPZuZJ6wzpmUq-g")

    if not bot_token:
        raise ValueError("BOT_TOKEN غير موجود!")

    application = (
        ApplicationBuilder()
        .token(bot_token)
        .build()
    )

    application.add_handler(
        CommandHandler("start", start_command)
    )

    application.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            handle_message
        )
    )

    print("Bot is running...")

    application.run_polling()


if __name__ == "__main__":
    main()
