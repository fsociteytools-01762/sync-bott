import discord
import requests
import threading
import queue
import time
import os

# ====== CONFIG (يُفضل استخدام environment variables) ======
DISCORD_TOKEN = os.getenv("DISCORD_TOKEN", "MTQ1ODA5OTM4NjYyOTQ5Mjc0Ng.GOY1Tz.V7p76arwbQjHDf5DEGW7_awymus2GNKLZMa_EI")
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN", "8350632078:AAF9LXEsdBerL-J9AJ3J2K20dmvMrLZOrYw")
TELEGRAM_CHAT_ID = int(os.getenv("TELEGRAM_CHAT_ID", "-1002568536391"))
DISCORD_CHANNEL_ID = int(os.getenv("DISCORD_CHANNEL_ID", "1360822517618708611"))
# ==========================================================

msg_queue = queue.Queue()

# ✅ إصلاح هنا: لا مسافات بعد /bot
TELEGRAM_API = f"https://api.telegram.org/bot8350632078:AAF9LXEsdBerL-J9AJ3J2K20dmvMrLZOrYw/getMe"

def send_text(text):
    try:
        response = requests.post(
            f"{TELEGRAM_API}/sendMessage",
            data={
                "chat_id": TELEGRAM_CHAT_ID,
                "text": text,
                "disable_web_page_preview": True
            },
            timeout=15  # زيادة timeout قليلاً
        )
        if response.status_code != 200:
            print(f"[-] Telegram text failed ({response.status_code}): {response.text}")
    except Exception as e:
        print("[-] Telegram text error:", e)

def send_photo(url):
    try:
        response = requests.post(
            f"{TELEGRAM_API}/sendPhoto",
            data={
                "chat_id": TELEGRAM_CHAT_ID,
                "photo": url
            },
            timeout=20
        )
        if response.status_code != 200:
            print(f"[-] Telegram photo failed ({response.status_code}): {response.text}")
    except Exception as e:
        print("[-] Telegram photo error:", e)

def telegram_worker():
    while True:
        try:
            item = msg_queue.get()
            if item["type"] == "text":
                send_text(item["content"])
            elif item["type"] == "photo":
                send_photo(item["content"])
            msg_queue.task_done()
        except Exception as e:
            print("[-] Worker error:", e)
        # لا حاجة لـ sleep هنا لأن get() يوقف الـ thread حتى يتوفر عنصر

# تشغيل الـ worker
threading.Thread(target=telegram_worker, daemon=True).start()

# إعداد Discord
intents = discord.Intents.default()
intents.message_content = True
client = discord.Client(intents=intents)

@client.event
async def on_ready():
    print(f"[+] Logged in as {client.user}")

@client.event
async def on_message(message):
    if message.author.bot or message.channel.id != DISCORD_CHANNEL_ID:
        return

    if message.content:
        msg_queue.put({
            "type": "text",
            "content": f"📢 إعلان جديد:\n\n{message.content}"
        })

    for attachment in message.attachments:
        if attachment.content_type and attachment.content_type.startswith("image"):
            msg_queue.put({
                "type": "photo",
                "content": attachment.url
            })

client.run(DISCORD_TOKEN)
