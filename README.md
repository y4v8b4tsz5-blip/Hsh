# بوت تحميل الفيديوهات

## التشغيل مع إعادة التشغيل التلقائي

1. ألغِ التوكن السابق من BotFather وأنشئ توكناً جديداً (التوكن السابق كان مضمناً في الكود ولا يزال يظهر في سجل Git).
2. انسخ `.env.example` إلى `.env` وضع التوكن الجديد.
3. شغّل البوت:

```bash
docker compose up -d --build
```

إعداد `restart: unless-stopped` يعيد تشغيل الحاوية عند توقفها أو عند عودة الجهاز، ما لم توقف الحاوية بنفسك.

## التشغيل المحلي

```bash
python -m pip install -r requirements.txt
export BOT_TOKEN="توكن_البوت"
python bot.py
```
