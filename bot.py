import os
from telegram import Update
from telegram.ext import ApplicationBuilder, ContextTypes, MessageHandler, filters
import yt_dlp

# دالة تحميل الفيديو
def download_video(url):
    os.makedirs('downloads', exist_ok=True)
    ydl_opts = {
        'outtmpl': 'downloads/%(id)s.%(ext)s',
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        return ydl.prepare_filename(info)

# معالجة الرسائل
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()
    
    # الرد على /start
    if text == '/start':
        await update.message.reply_text('مرحباً')
        return

    # معالجة روابط الفيديو
    if text.startswith('http'):
        file_path = download_video(text)
        try:
            with open(file_path, 'rb') as video_file:
                await update.message.reply_video(video=video_file)
        finally:
            if os.path.exists(file_path):
                os.remove(file_path)

if __name__ == '__main__':
    BOT_TOKEN = '7077951327:AAH2FUQUHGusd_FVkkOWJPZuZJ6wzpmUq-g' # تأكد من الرمز
    application = ApplicationBuilder().token(BOT_TOKEN).build()
    
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    application.run_polling()
