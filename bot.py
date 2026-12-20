import os
from telegram import Update
from telegram.ext import ApplicationBuilder, ContextTypes, MessageHandler, filters
import yt_dlp

# دالة تحميل الفيديو
def download_video(url):
    ydl_opts = {}
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])

# معالجة الرسائل
async def handle_message(update: Update, context:
    text = update.message.text.strip()
    if text.startswith("http"):
        print(f"جاري التحميل: {text}")
        download_video(text)
        await update.message.reply_text("تم التحميل بنجاح!")

if __name__ == "__main__":
    # استبدل TOKEN بتوكن البوت الخاص بك من BotFather
    BOT_TOKEN = "7077951327:AAH2FUQUHGusd_FVkkOWJPZuZJ6wzpmUq-g"
    application = ApplicationBuilder().token(BOT_TOKEN).build()

    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    application.run_polling()
