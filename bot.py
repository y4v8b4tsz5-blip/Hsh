import asyncio
import os
from pathlib import Path

import yt_dlp
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

DOWNLOAD_DIR = Path("downloads")


def download_video(url: str) -> str:
    DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)

    ydl_opts = {
        "outtmpl": str(DOWNLOAD_DIR / "%(id)s.%(ext)s"),
        "format": "best[ext=mp4]/best",
        "noplaylist": True,
        "quiet": True,
        "no_warnings": True,
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        file_path = ydl.prepare_filename(info)

    if not os.path.isfile(file_path):
        raise FileNotFoundError("لم يتم العثور على ملف الفيديو بعد التحميل.")

    return file_path


async def start_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
) -> None:
    if update.message:
        await update.message.reply_text(
            "مرحباً بك! 👋\nأرسل رابط فيديو عامّاً تملك حق تنزيله."
        )


async def handle_message(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
) -> None:
    if not update.message or not update.message.text:
        return

    url = update.message.text.strip()

    if not url.startswith(("https://", "http://")):
        await update.message.reply_text("يرجى إرسال رابط يبدأ بـ http:// أو https://")
        return

    status_msg = await update.message.reply_text("⏳ جارٍ تحميل الفيديو...")
    file_path = None

    try:
        file_path = await asyncio.to_thread(download_video, url)

        with open(file_path, "rb") as video_file:
            await update.message.reply_video(
                video=video_file,
                caption="✅ تم تحميل الفيديو.",
                supports_streaming=True,
            )

    except Exception:
        await update.message.reply_text(
            "❌ تعذر تحميل الفيديو أو إرساله. "
            "قد يكون الرابط غير مدعوم أو الفيديو كبيراً."
        )

    finally:
        if file_path and os.path.isfile(file_path):
            try:
                os.remove(file_path)
            except OSError:
                pass

        try:
            await status_msg.delete()
        except Exception:
            pass


def main() -> None:
    # قراءة التوكن من متغير البيئة BOT_TOKEN مع توفير القيمة كخيار احتياطي
    bot_token = os.environ.get(
        "BOT_TOKEN", "7077951327:AAEZXaQN3bWfGAXxqyr4u91TVBqPQPfyoAI"
    ).strip()

    if not bot_token:
        raise RuntimeError(
            "BOT_TOKEN غير مضبوط. أضفه في Environment Variables."
        )

    application = ApplicationBuilder().token(bot_token).build()

    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message)
    )

    print("Bot is running...")
    application.run_polling()


if __name__ == "__main__":
    main()
