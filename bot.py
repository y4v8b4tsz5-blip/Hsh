import asyncio
import logging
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

# ضع التوكن هنا مؤقتاً فقط إذا لم تضفه في Environment Variables في Render
# الأفضل والأكثر أماناً إضافته في Render باسم BOT_TOKEN وترك هذا المتغير فارغاً ""
BOT_TOKEN = "7077951327:AAEc2j_B3OzuCMfnjaMOGleEEv1AkT5p8G4"

DOWNLOAD_DIR = Path("downloads")
MAX_FILE_SIZE_BYTES = 49 * 1024 * 1024  # 49 MB لتفادي حد تيليجرام (50 MB)

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)


def download_video(url: str) -> str:
    DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)

    ydl_opts = {
        "outtmpl": str(DOWNLOAD_DIR / "%(id)s.%(ext)s"),
        "format": "best[ext=mp4][filesize<49M]/best[ext=mp4]/best",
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
        file_size = os.path.getsize(file_path)

        if file_size > MAX_FILE_SIZE_BYTES:
            await update.message.reply_text(
                "❌ حجم الفيديو أكبر من الحد المسموح به في تيليجرام (50 ميجابايت)."
            )
            return

        with open(file_path, "rb") as video_file:
            await update.message.reply_video(
                video=video_file,
                caption="✅ تم تحميل الفيديو.",
                supports_streaming=True,
                read_timeout=120,
                write_timeout=120,
            )

    except Exception as exc:
        logger.exception("فشل تحميل أو إرسال الفيديو: %s", exc)
        await update.message.reply_text(
            "❌ تعذر تحميل الفيديو أو إرساله. "
            "قد يكون الرابط غير مدعوم أو محمي أو أكبر من حد تيليجرام."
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
    bot_token = (os.environ.get("BOT_TOKEN") or BOT_TOKEN).strip()

    if not bot_token:
        raise RuntimeError(
            "BOT_TOKEN غير مضبوط. أضفه في Environment Variables."
        )

    application = ApplicationBuilder().token(bot_token).build()
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message)
    )

    logger.info("البوت يعمل الآن...")
    application.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()
