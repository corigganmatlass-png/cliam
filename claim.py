import asyncio
import re
import requests
from telethon import TelegramClient, events

# === Your Telegram credentials ===
api_id = 28205535
api_hash = "892930d130b1e2efc5b6f15b91c5e44b"
phone_number = "+8801710996579"   # your login number
group_id = -3609250715            # group id (negative for supergroups)
admin_ids = {6112784756, 6269987035, 8042929204}
bot_username = "@yoshichkbot"

# === Notifier bot details ===
NOTIFIER_BOT_TOKEN = "7521603988:AAHGK2UouLRrAgHYid2jUAr6dwl9c5qJycs"
YOUR_UID = 1762271034  # your Telegram UID

def notify(message: str):
    """Send a notification to your personal Telegram via notifier bot"""
    url = f"https://api.telegram.org/bot{NOTIFIER_BOT_TOKEN}/sendMessage"
    data = {"chat_id": YOUR_UID, "text": message}
    try:
        requests.post(url, data=data)
    except Exception as e:
        print(f"⚠️ Failed to send notification: {e}")

# === Create client ===
client = TelegramClient("session_name", api_id, api_hash)

# === Listen for /key from admins ===
@client.on(events.NewMessage(chats=group_id))
async def handler(event):
    sender = await event.get_sender()
    sender_id = sender.id

    # Step 1: Detect /key from admin
    if sender_id in admin_ids and event.message.message.strip().startswith("/key"):
        print(f"🔍 Detected /key from admin {sender_id}")
        notify(f"🔑 Admin {sender_id} triggered /key in group")

    # Step 2: Detect bot reply containing claim command
    if event.sender and event.sender.username and "yoshi" in event.sender.username.lower():
        text = event.message.message
        match = re.search(r"(/claim\s+\S+)", text)
        if match:
            claim_command = match.group(1)
            print(f"🎯 Found claim command: {claim_command}")

            # Step 3: Send to bot inbox
            try:
                await client.send_message(bot_username, claim_command)
                print(f"✅ Sent to {bot_username}: {claim_command}")
                notify(f"✅ Claimed key: {claim_command}")
            except Exception as e:
                print(f"❌ Error sending claim: {e}")
                notify(f"❌ Error sending claim: {e}")

# === Main entry point ===
async def main():
    try:
        await client.start(phone_number)
        print("🚀 Listening for /key and bot replies...")
        notify("🚀 Claim bot started successfully and is listening...")
        await client.run_until_disconnected()
    except Exception as e:
        notify(f"❌ Claim bot crashed: {e}")
    finally:
        notify("🛑 Claim bot stopped or VPS offline")

if __name__ == "__main__":
    asyncio.run(main())