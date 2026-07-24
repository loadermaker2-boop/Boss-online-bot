import os
import sys
import subprocess

# --- [ AUTOMATIC DEPENDENCY INSTALLER ] ---
try:
    from telethon import TelegramClient, events, Button
    from telethon.sessions import StringSession
    from telethon.tl.functions.channels import JoinChannelRequest, LeaveChannelRequest
    from telethon.tl.functions.messages import ImportChatInviteRequest, SendReactionRequest, GetMessagesRequest
    from telethon.tl.functions.account import UpdateStatusRequest
    from telethon.tl.functions.phone import JoinGroupCallRequest, LeaveGroupCallRequest, GetGroupCallRequest
    from telethon.tl.functions.channels import GetFullChannelRequest
    from telethon.tl.types import ReactionEmoji, InputGroupCall, DataJSON
    from telethon.errors import SessionPasswordNeededError
except ImportError:
    print("⚠️ Telethon nahi mila! Automatic install kiya ja raha hai...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "telethon", "cryptg"])
        print("✅ Telethon successfully install ho gaya! Script restart ho rahi hai...\n")
        os.execv(sys.executable, ['python'] + sys.argv)
    except Exception as e:
        print(f"❌ Automatic installation fail ho gayi: {e}")
        sys.exit(1)

import json
import asyncio
import random

# --- [ CONFIG - SECURE ENVIRONMENT VARIABLES ] ---
API_ID = int(os.getenv("API_ID", "36840168"))
API_HASH = os.getenv("API_HASH", "010ef45302ba6c7e0515dea05784fdc8")
BOT_TOKEN = os.getenv("BOT_TOKEN", "8974291856:AAGk1VDM6hzVO7JVfTEiRaH7rq7ya_BGPZo")
OWNER_ID = int(os.getenv("OWNER_ID", "5826061877"))

SUDO_FILE = "sudoers.json"
SUPER_SUDO_FILE = "super_sudoers.json"
DB_FILE = "titan_sessions.json"
WELCOME_PIC = "https://missing-tan-xya9g9mrok.edgeone.app/IMG_20260310_131824_473.jpg"

def load_sudo():
    if not os.path.exists(SUDO_FILE): return []
    with open(SUDO_FILE, "r") as f: return json.load(f)

def save_sudo(data):
    with open(SUDO_FILE, "w") as f: json.dump(data, f, indent=4)

def load_super_sudo():
    if not os.path.exists(SUPER_SUDO_FILE): return []
    with open(SUPER_SUDO_FILE, "r") as f: return json.load(f)

def save_super_sudo(data):
    with open(SUPER_SUDO_FILE, "w") as f: json.dump(data, f, indent=4)

def load_db():
    if not os.path.exists(DB_FILE): return []
    with open(DB_FILE, "r") as f: return json.load(f)

def save_db(data):
    with open(DB_FILE, "w") as f: json.dump(data, f, indent=4)

# Bot initialization
bot = TelegramClient('shooter_master', API_ID, API_HASH).start(bot_token=BOT_TOKEN)
STATE = {}; DATA_HOLDER = {}; TEMP_CLIENTS = {}
ACTIVE_VC_CLIENTS = []  # VC me bethi IDs ke sessions ko hold rakhne ke liye

def get_owner_menu():
    return [
        [Button.inline("👤 ᴀᴅᴅ ɴᴇᴡ ɪᴅ", data="login"), Button.inline("🚀 sᴛᴀʀᴛ ᴊᴏɪɴᴇʀ", data="vc_join")],
        [Button.inline("🎙️ ᴠᴄ ᴊᴏɪɴᴇʀ", data="start_vc_joiner"), Button.inline("🛑 ᴠᴄ ʟᴇᴀᴠᴇ (ᴏғғ)", data="stop_vc_joiner")],
        [Button.inline("🔥 ʀᴇᴀᴄᴛɪᴏɴ + ᴠɪᴇᴡ", data="react_view")],
        [Button.inline("⚡ ᴀᴅᴅ sᴜᴘᴇʀ ᴀᴅᴍɪɴ", data="add_sadm_btn"), Button.inline("🚫 ʀᴇᴍᴏᴠᴇ sᴜᴘᴇʀ", data="rem_sadm_btn")],
        [Button.inline("👑 ᴀᴅᴅ ᴀᴅᴍɪɴ", data="add_adm_btn"), Button.inline("🚫 ʀᴇᴍᴏᴠᴇ ᴀᴅᴍɪɴ", data="rem_adm_btn")],
        [Button.inline("🔑 ɢᴇᴛ ᴏᴛᴘ", data="get_otp_btn"), Button.inline("👑 ʙᴏᴛ ᴏᴡɴᴇʀ", data="owner_info")],
        [Button.inline("🗑️ ғᴀᴄᴛᴏʀʏ ʀᴇsᴇᴛ", data="reset")]
    ]

def get_super_admin_menu():
    return [
        [Button.inline("👤 ᴀᴅᴅ ɴᴇᴡ ɪᴅ", data="login"), Button.inline("🚀 sᴛᴀʀᴛ ᴊᴏɪɴᴇʀ", data="vc_join")],
        [Button.inline("🎙️ ᴠᴄ ᴊᴏɪɴᴇʀ", data="start_vc_joiner"), Button.inline("🛑 ᴠᴄ ʟᴇᴀᴠᴇ (ᴏғғ)", data="stop_vc_joiner")],
        [Button.inline("🔥 ʀᴇᴀᴄᴛɪᴏɴ + ᴠɪᴇᴡ", data="react_view")],
        [Button.inline("👑 ᴀᴅᴅ ᴀᴅᴍɪɴ", data="add_adm_btn"), Button.inline("🚫 ʀᴇᴍᴏᴠᴇ ᴀᴅᴍɪɴ", data="rem_adm_btn")]
    ]

def get_admin_menu():
    return [
        [Button.inline("👤 ᴀᴅᴅ ɴᴇᴡ ɪᴅ", data="login"), Button.inline("🚀 sᴛᴀʀᴛ ᴊᴏɪɴᴇʀ", data="vc_join")],
        [Button.inline("🎙️ ᴠᴄ ᴊᴏɪɴᴇʀ", data="start_vc_joiner"), Button.inline("🛑 ᴠᴄ ʟᴇᴀᴠᴇ (ᴏғғ)", data="stop_vc_joiner")],
        [Button.inline("🔥 ʀᴇᴀᴄᴛɪᴏɴ + ᴠɪᴇᴡ", data="react_view")]
    ]

@bot.on(events.NewMessage(pattern='/start'))
async def start(event):
    uid = event.sender_id
    super_sudoers = load_super_sudo()
    sudoers = load_sudo()
    if uid != OWNER_ID and uid not in super_sudoers and uid not in sudoers: return
    db = load_db()
    if uid == OWNER_ID:
        title = "👑 ᴏᴡɴᴇʀ ᴘᴀɴᴇʟ (ᴍᴀsᴛᴇʀ ᴍᴏᴅᴇ) 👑"
        menu = get_owner_menu()
    elif uid in super_sudoers:
        title = "⚡ sᴜᴘᴇʀ ᴀᴅᴍɪɴ ᴘᴀɴᴇʟ ⚡"
        menu = get_super_admin_menu()
    else:
        title = "👥 ᴀᴅᴍɪɴ ᴘᴀɴᴇʟ 👥"
        menu = get_admin_menu()
    cap = f"💠 𝗕𝗢𝗦𝗦𝗠𝗢𝗗𝗦 ᴠ20.0 💠\n━━━━━━━━━━━━━━━━━━━━━\n{title}\n🔑 ᴀᴄᴛɪᴠᴇ ɪᴅs: {len(db)} Units\n🎙️ ᴀᴄᴛɪᴠᴇ ᴠᴄ ɪDs: {len(ACTIVE_VC_CLIENTS)} Units"
    try: await bot.send_file(event.chat_id, WELCOME_PIC, caption=cap, buttons=menu)
    except: pass

@bot.on(events.CallbackQuery)
async def callback_handler(event):
    uid = event.sender_id
    super_sudoers = load_super_sudo()
    sudoers = load_sudo()
    if uid != OWNER_ID and uid not in super_sudoers and uid not in sudoers: return
    data = event.data.decode()
    try: await event.answer()
    except: pass

    if data == "vc_join": 
        STATE[uid] = "step_link"
        await event.respond("🔗 Send Target Link!")
    elif data == "start_vc_joiner":
        STATE[uid] = "vc_target_link"
        await event.respond("🎙️ VC Target Group/Channel Link Bhejo:")
    elif data == "stop_vc_joiner":
        m = await event.respond("🛑 Sabhi IDs ko VC se hataya ja raha hai...")
        asyncio.create_task(run_vc_leave(m))
    elif data == "login": 
        STATE[uid] = "input_phone"
        await event.respond("📲 Number bhejo (+91...):")
    elif data == "react_view": 
        STATE[uid] = "react_link"
        await event.respond("⚡ Send Exact Post Link:")
    elif data == "owner_info": 
        await event.respond(f"👑 ʙᴏᴛ ᴏᴡɴᴇʀ: @BOSSMODSPRO1\nID: {OWNER_ID}")
    elif data == "add_adm_btn" and (uid == OWNER_ID or uid in super_sudoers): 
        await event.respond("✍️ type: /admin ID")
    elif data == "rem_adm_btn" and (uid == OWNER_ID or uid in super_sudoers): 
        await event.respond("✍️ type: /unadmin ID")
    elif data == "add_sadm_btn" and uid == OWNER_ID: 
        await event.respond("✍️ type: /addsuper ID")
    elif data == "rem_sadm_btn" and uid == OWNER_ID: 
        await event.respond("✍️ type: /rmsuper ID")
    elif data == "reset" and uid == OWNER_ID:
        if os.path.exists(DB_FILE): 
            os.remove(DB_FILE)
            await event.respond("🗑️ Database Wiped!")
    elif data == "get_otp_btn" and uid == OWNER_ID:
        db = load_db()
        if not db: return await event.respond("⚠️ Database Empty!")
        btns = [[Button.inline(f"📱 {a['phone']}", data=f"fetchotp_{a['phone']}")] for a in db]
        await event.respond("🔑 Select ID:", buttons=btns)
    elif data.startswith("fetchotp_") and uid == OWNER_ID:
        phone = data.replace("fetchotp_", "")
        db = load_db()
        target_acc = next((x for x in db if x['phone'] == phone), None)
        if target_acc:
            p2fa = target_acc.get("password_2fa", "No 2FA")
            m = await event.respond(f"⏳ {phone} se credentials nikal rahe hain...")
            try:
                cl = TelegramClient(StringSession(target_acc['string']), API_ID, API_HASH)
                await cl.connect()
                msgs = await cl.get_messages(777000, limit=1)
                otp_text = msgs[0].message if msgs else "No message."
                await cl.disconnect()
                await m.edit(f"📱 ID: {phone}\n🔒 2FA: {p2fa}\n📩 OTP: {otp_text}")
            except: 
                await m.edit("❌ Timeout Error!")

@bot.on(events.NewMessage)
async def message_handler(event):
    uid = event.sender_id
    if event.text.startswith('/'): return
    super_sudoers = load_super_sudo()
    sudoers = load_sudo()
    if uid != OWNER_ID and uid not in super_sudoers and uid not in sudoers: return
    text = event.text.strip()
    
    if STATE.get(uid) == "vc_target_link":
        DATA_HOLDER[uid] = {"vc_link": text}
        STATE[uid] = "vc_member_qty"
        await event.reply("🔢 Kitne members ko live VC me bithana hai?")

    elif STATE.get(uid) == "vc_member_qty":
        try:
            qty = int(text)
            link = DATA_HOLDER[uid]["vc_link"]
            STATE[uid] = None
            m = await event.reply("🎙️ Connecting IDs to VC...")
            asyncio.create_task(run_vc_joiner(load_db(), link, qty, m))
        except ValueError:
            await event.reply("❌ Invalid number! Sirf numbers daalein:")

    elif STATE.get(uid) == "step_link":
        DATA_HOLDER[uid] = {"link": text}
        STATE[uid] = "step_id_qty"
        await event.reply("🔢 Kitni IDs se request dalwani hai? (e.g. 2, 10)")

    elif STATE.get(uid) == "step_id_qty":
        try:
            DATA_HOLDER[uid]["id_qty"] = int(text)
        except ValueError:
            return await event.reply("❌ Invalid number! Sirf numbers daalein:")
        STATE[uid] = "step_delay_sec"
        await event.reply("⏳ Kitne SECONDS ke interval pe request jaye? (e.g. 2, 5)")

    elif STATE.get(uid) == "step_delay_sec":
        try:
            DATA_HOLDER[uid]["delay"] = int(text)
        except ValueError:
            return await event.reply("❌ Invalid delay time! Enter seconds:")
        
        STATE[uid] = None
        d = DATA_HOLDER[uid]
        m = await event.reply("⚙️ Starting Joiner Engine...")
        asyncio.create_task(run_task(load_db(), d['link'], d['id_qty'], d['delay'], m))

    elif STATE.get(uid) == "react_link":
        DATA_HOLDER[uid] = {"post_link": text}
        STATE[uid] = "react_emoji"
        await event.reply("🔥 Enter Emoji:")

    elif STATE.get(uid) == "react_emoji":
        STATE[uid] = None
        m = await event.reply("⚡ Processing Reactions + Target Views...")
        asyncio.create_task(run_reaction_view(load_db(), DATA_HOLDER[uid]['post_link'], text, m))

    elif STATE.get(uid) == "input_phone":
        cl = TelegramClient(StringSession(), API_ID, API_HASH)
        await cl.connect()
        res = await cl.send_code_request(text)
        TEMP_CLIENTS[uid] = {"cl": cl, "phone": text, "hash": res.phone_code_hash}
        STATE[uid] = "input_otp"
        await event.reply("📩 Enter OTP:")

    elif STATE.get(uid) == "input_otp":
        data = TEMP_CLIENTS[uid]
        try:
            await data["cl"].sign_in(data["phone"], text, phone_code_hash=data["hash"])
            db = load_db()
            db.append({"phone": data["phone"], "string": data["cl"].session.save(), "password_2fa": "No 2FA"})
            save_db(db)
            await event.reply(f"✅ ID added! Total: {len(db)}")
            STATE[uid] = None
        except SessionPasswordNeededError:
            STATE[uid] = "input_2fa"
            await event.reply("🔒 Enter 2FA Password:")

    elif STATE.get(uid) == "input_2fa":
        data = TEMP_CLIENTS[uid]
        try:
            await data["cl"].sign_in(password=text)
            db = load_db()
            db.append({"phone": data["phone"], "string": data["cl"].session.save(), "password_2fa": text})
            save_db(db)
            await event.reply(f"✅ ID added! Total: {len(db)}")
            STATE[uid] = None
        except Exception:
            await event.reply("❌ Wrong Password! Re-enter:")

@bot.on(events.NewMessage)
async def cmd_handler(event):
    uid = event.sender_id
    text = event.text.strip()
    if not text.startswith('/'): return
    
    if uid == OWNER_ID:
        if text.startswith('/addsuper'):
            try:
                new_id = int(text.split()[1])
                ss = load_super_sudo()
                if new_id not in ss: ss.append(new_id)
                save_super_sudo(ss)
                await event.reply("✅ Super Admin Added!")
            except: pass
        elif text.startswith('/rmsuper'):
            try:
                target = int(text.split()[1])
                ss = load_super_sudo()
                if target in ss: ss.remove(target)
                save_super_sudo(ss)
                await event.reply("🚫 Super Admin Removed!")
            except: pass
            
    if uid == OWNER_ID or uid in load_super_sudo():
        if text.startswith('/admin'):
            try:
                new_id = int(text.split()[1])
                sudoers = load_sudo()
                if new_id not in sudoers: sudoers.append(new_id)
                save_sudo(sudoers)
                await event.reply("✅ Admin Added!")
            except: pass
        elif text.startswith('/unadmin'):
            try:
                target = int(text.split()[1])
                sudoers = load_sudo()
                if target in sudoers: sudoers.remove(target)
                save_sudo(sudoers)
                await event.reply("🚫 Admin Removed!")
            except: pass

async def run_task(db, link, id_qty, delay_sec, msg):
    if not db: return await msg.edit("⚠️ Database Empty!")
    usable_qty = min(id_qty, len(db))
    selected_db = random.sample(db, usable_qty)
    success_count = 0
    
    for idx, acc in enumerate(selected_db, start=1):
        client = TelegramClient(StringSession(acc['string']), API_ID, API_HASH)
        try:
            await client.connect()
            is_online = random.random() < 0.70
            await client(UpdateStatusRequest(offline=not is_online))
            if "+" in link or "joinchat/" in link:
                invite_hash = link.split('/')[-1].replace('+', '')
                await client(ImportChatInviteRequest(invite_hash))
            else:
                await client(JoinChannelRequest(await client.get_entity(link)))
            success_count += 1
            status_txt = "🟢 Online" if is_online else "🔴 Offline"
            await msg.edit(f"🚀 Sent Request: {success_count}/{usable_qty}\n📱 Last ID: {acc['phone']} ({status_txt})")
        except Exception as e:
            await msg.edit(f"⚠️ Error with ID {acc['phone']}: {str(e)[:30]}")
        finally:
            try: await client.disconnect()
            except: pass

        if idx < usable_qty: await asyncio.sleep(delay_sec)
    await msg.edit(f"🏁 Mission Completed!\n⚡ Total Requests Sent: {success_count}/{usable_qty}")

async def run_vc_joiner(db, group_link, qty, msg):
    global ACTIVE_VC_CLIENTS
    if not db: return await msg.edit("⚠️ Database Empty!")
    usable_qty = min(qty, len(db))
    selected_db = random.sample(db, usable_qty)
    joined_vc = 0

    for acc in selected_db:
        client = TelegramClient(StringSession(acc['string']), API_ID, API_HASH)
        try:
            await client.connect()
            is_online = random.random() < 0.70
            await client(UpdateStatusRequest(offline=not is_online))
            
            target_entity = None
            if "+" in group_link or "joinchat/" in group_link:
                invite_hash = group_link.split('/')[-1].replace('+', '')
                try:
                    chat_res = await client(ImportChatInviteRequest(invite_hash))
                    target_entity = chat_res.chats[0]
                except Exception:
                    target_entity = await client.get_entity(group_link)
            else:
                target_entity = await client.get_entity(group_link)
                try: await client(JoinChannelRequest(target_entity))
                except Exception: pass

            full_channel_info = await client(GetFullChannelRequest(target_entity))
            call_info = full_channel_info.full_chat.call

            if call_info:
                full_chat = await client.get_input_entity(target_entity)
                # Fixed JoinGroupCallRequest by adding 'params' parameter
                await client(JoinGroupCallRequest(
                    call=call_info, 
                    join_as=full_chat, 
                    muted=True, 
                    video_stopped=True,
                    params=DataJSON(data='{}')
                ))
                joined_vc += 1
                ACTIVE_VC_CLIENTS.append({"client": client, "chat": target_entity, "call": call_info})
                await msg.edit(f"🎙️ VC Status: {joined_vc}/{usable_qty} IDs Live VC me baith gayi hain!")
            else:
                await msg.edit("⚠️ VC Live nahi hai! Pehle Group/Channel me VC Start karein.")
                await client.disconnect()
                return
        except Exception as e:
            print(f"VC Join Error ({acc['phone']}): {e}")
            try: await client.disconnect()
            except: pass
        await asyncio.sleep(1.5)
    await msg.edit(f"🏁 **VC Joiner Done! Total {joined_vc}/{usable_qty} IDs VC par active hain.**\n🛑 VC se hatane ke liye '🛑 ᴠᴄ ʟᴇᴀᴠᴇ (ᴏғғ)' dabaen.")

async def run_vc_leave(msg):
    global ACTIVE_VC_CLIENTS
    if not ACTIVE_VC_CLIENTS: return await msg.edit("⚠️ VC me koi ID active nahi hai!")
    left_count = 0
    total = len(ACTIVE_VC_CLIENTS)

    for item in ACTIVE_VC_CLIENTS:
        client = item["client"]
        call_info = item["call"]
        try:
            if client.is_connected():
                await client(LeaveGroupCallRequest(call=call_info, source=0))
                await client.disconnect()
                left_count += 1
        except Exception as e:
            print(f"VC Leave Error: {e}")
            try: await client.disconnect()
            except: pass

    ACTIVE_VC_CLIENTS.clear()
    await msg.edit(f"🛑 **VC Leave Successful! Total {left_count}/{total} IDs VC se hat gayi hain.**")

async def run_reaction_view(db, post_link, emoji, msg):
    try: 
        parts = post_link.split('/')
        msg_id = int(parts[-1])
        channel = parts[-2]
    except: 
        return await msg.edit("❌ Invalid Link!")
    
    if not db: return await msg.edit("⚠️ Database Empty!")
    done = 0
    
    for acc in db:
        client = TelegramClient(StringSession(acc['string']), API_ID, API_HASH)
        try:
            await client.connect()
            is_online = random.random() < 0.70
            await client(UpdateStatusRequest(offline=not is_online))
            entity = await client.get_entity(channel)
            await client(GetMessagesRequest(id=[msg_id]))
            await client(SendReactionRequest(peer=entity, msg_id=msg_id, reaction=[ReactionEmoji(emoticon=emoji)]))
            done += 1
            await msg.edit(f"⚡ Processed: {done} IDs Registered Views!")
            await client.disconnect()
            await asyncio.sleep(2)
        except:
            try: await client.disconnect()
            except: pass
            await asyncio.sleep(1)
            
    await msg.edit(f"🏁 **Reaction + View Engine Done for {done} units!**")

print("\n\033[1;32m BOSS ʙᴏᴛ ʟɪᴠᴇ ɴᴏᴡ 👑 \033[0m\n")
bot.run_until_disconnected()
