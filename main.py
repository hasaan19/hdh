from telethon.sync import TelegramClient
from telethon import events
from telethon.errors import FloodWaitError
import asyncio

api_id = 12570153
api_hash = '83549df526de9de2d518df1c17ef2410'
phone = '+9647865772505'

client = TelegramClient('session_America ', api_id, api_hash)

selected_chat_id = None  # تخزين القروب المحدد

# أمر /تحديد
@client.on(events.NewMessage(pattern='/تحديد'))
async def set_group(event):
    global selected_chat_id

    chat = await event.get_chat()
    sender = await event.get_sender()
    me = await client.get_me()

    # فقط انت تقدر تفعل
    if sender.id != me.id:
        return

    # لازم تكون أدمن بالقروب
    if not (event.is_group or event.is_channel):
        return await event.reply("❌ هذا الأمر يستخدم فقط داخل المجموعات.")

    permissions = await client.get_permissions(chat, me)
    if not permissions.is_admin:
        return await event.reply("❌ مو أدمن، ما أقدر أحدد القروب.")

    selected_chat_id = chat.id
    await event.reply(f"✅ تم تحديد هذه المجموعة بنجاح!\n📌 سيتم تنفيذ /احذفلي داخل هذه المجموعة فقط.")

# أمر /احذفلي
@client.on(events.NewMessage(pattern='/احذفلي'))
async def delete_user_messages(event):
    global selected_chat_id

    chat = await event.get_chat()
    if chat.id != selected_chat_id:
        return  # تجاهل إن لم تكن في القروب المحدد

    target = await event.get_sender()

    await event.reply(f"🧹 جارٍ حذف جميع رسائل: {target.first_name}")

    count_deleted = 0
    batch = []

    try:
        async for msg in client.iter_messages(chat, from_user=target.id):
            batch.append(msg.id)

            if len(batch) >= 100:
                try:
                    await client.delete_messages(chat, batch, revoke=True)
                    count_deleted += len(batch)
                    batch = []
                except FloodWaitError as e:
                    await asyncio.sleep(e.seconds + 2)

        # حذف الباقي
        if batch:
            await client.delete_messages(chat, batch, revoke=True)
            count_deleted += len(batch)

    except Exception as e:
        print(f"خطأ: {e}")

    await event.reply(f"✅ تم حذف {count_deleted} رسالة للمستخدم {target.first_name}")

async def main():
    await client.start(phone=phone)
    print("✔️ تسجيل الدخول ناجح.")
    await client.run_until_disconnected()

asyncio.run(main())