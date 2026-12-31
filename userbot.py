# Shaxsiy akkauntga AI javobchi. requirements.txt ga: pyrofork
import asyncio, json, os, time, urllib.request
from pyrogram import Client, filters

app = Client("me", api_id=int(os.environ["API_ID"]), api_hash=os.environ["API_HASH"],
             session_string=os.environ["SESSION_STRING"], in_memory=True)
KEY = os.environ["GEMINI_KEY"]
MODEL = os.environ.get("MODEL", "gemini-flash-latest")
tarix, oxirgi = {}, {}

def ai(history):
    body = {
        "systemInstruction": {"parts": [{"text":
            "Sen akkaunt egasining AI yordamchisisan. Uning o'zi deb tanishtirma. "
            "Savolga qisqa va aniq, so'ralgan tilda javob ber. "
            "Egasi nomidan va'da berma, shaxsiy ma'lumot aytma."}]},
        "contents": history}
    req = urllib.request.Request(
        f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent",
        json.dumps(body).encode(),
        {"Content-Type": "application/json", "x-goog-api-key": KEY})
    with urllib.request.urlopen(req, timeout=60) as r:
        parts = json.load(r)["candidates"][0]["content"]["parts"]
    return "".join(p.get("text", "") for p in parts).strip()

# faqat shaxsiy chat, matn; botlar, o'zingiz va Telegram xabarlari chetlab o'tiladi
@app.on_message(filters.private & filters.incoming & filters.text & ~filters.bot & ~filters.me & ~filters.service)
async def javob(client, m):
    uid = m.chat.id
    if uid == 777000 or time.time() - oxirgi.get(uid, 0) < 10:
        return
    oxirgi[uid] = time.time()
    h = tarix.get(uid, [])[-8:] + [{"role": "user", "parts": [{"text": m.text[:2000]}]}]
    try:
        text = await asyncio.to_thread(ai, h)
        await m.reply_text("🤖 " + text[:4000])
        tarix[uid] = h + [{"role": "model", "parts": [{"text": text}]}]
    except Exception as e:
        print("Xato:", type(e).__name__, getattr(e, "code", ""))

app.run()
