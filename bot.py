import os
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
        "noplaylist": True,
        "format": "mp4/best",
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        return ydl.prepare_filename(info)


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message:
        await update.message.reply_text("مرحباً")


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.message.text:
        return

    text = update.message.text.strip()

    if text == "/start":
        await update.message.reply_text("مرحباً")
        return

    if not text.startswith(("http://", "https://")):
        await update.message.reply_text("أرسل رابط فيديو صحيح.")
        return

    status_msg = await update.message.reply_text("جاري التحميل...")
    file_path = None

    try:
        file_path = download_video(text)
        with open(file_path, "rb") as video_file:
            await update.message.reply_video(video=video_file)
    except Exception as exc:
        await update.message.reply_text(f"تعذر تحميل أو إرسال الفيديو: {exc}")
    finally:
        if file_path and os.path.exists(file_path):
            try:
                os.remove(file_path)
            except Exception:
                pass
        try:
            await status_msg.delete()
        except Exception:
            pass


if __name__ == "__main__":
    # الأفضل تحطه في Environment Variables في Render باسم BOT_TOKEN
    bot_token = os.environ.get(
        "BOT_TOKEN",
        "7077951327:AAH2FUQUHGusd_FVkkOWJPZuZJ6wzpmUq-g",
    ).strip()

    application = ApplicationBuilder().token(bot_token).build()
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    application.run_polling()
