#config.py | kutubxonalar
import telebot
from telebot.types import *
from config import *
from datetime import datetime, timedelta
from telebot.types import Message , InlineKeyboardMarkup, InlineKeyboardButton , ChatPermissions
from telebot.types import Message
from telebot import types
from rapidfuzz import process, fuzz
import time
from database import *
import os
import requests
# kutubxonalar tugadi

# vaqtinchalik xotira
NEW_SERIAL = {}
CAPTION = {}
FILE_ID = {}
IMGBB_API_KEY = "de55c2e41077612eb0a371e95ac2b170"
DEFAULT_IMAGE = "https://telegra.ph/file/b606eb049d503c5d3d2fc.jpg"


# vaqtinchalik xotira tugadi



# Admin o'zgaruvchilari
ADMIN_ID = [5921733345, 1739407678 ]
# Admin o'zgaruvchilari tugadi

OWNER_ID = ADMIN_ID[0]

#token
token = "6459135662:AAG4h2rVTkeglOf77aEFWyvI0IbnpIIwcJQ"
bot = telebot.TeleBot(token,parse_mode='html')
#token tugadi

# shorts bo'limi



dub_text=f"""
<b>🛑 Qoidalarni o'qib chqing  🛑

1) Yoshi 16-17 dan oshgan bo'lishi kerak
2) Dublyaj qilish bo'yicha tushunchasi bo'lishi kerak
3) Shevada gapirmasligi kerak
4) Iloji boricha chet tilini bilishi kerak (shart emas)
5) Berilgan topshiriqni vaqtida bajarib o'z ishiga puxta yondashish kerak
6) Boshqa fan dublarda ishlamasligi shart</b>

<blockquote>Qoidalarga rozi bo'lsangiz tugmani bosing</blockquote>"""

dub2_text= f"""<b>
🖊 Endi esa Ismingiz yoshingiz va tajribangiz haqida adminga yozing
</b>
<blockquote>🚫 Muomilasi yoqlar spam bo'ladi</blockquote>"""

admin_text=f"""
👮🏻‍♀️ Adminlik turlari :

1) Kanalga edit va qiziqarli post tashlash,
2) Botga Film yuklash uchun ,
3) Gruhda saavollarga javob berish ,
4) Anime , Dorama , Kino topish uchun
5) Pymovie instgarmi uchun

<blockquote>Bu eng masulyatli ishlar</blockquote>"""

def private_chat_only(func):
    def wrapper(message: Message):
        if message.chat.type == 'private':
            return func(message)
        else:
            try:
                bot.delete_message(message.chat.id, message.message_id)
            except Exception as e:
                print(f"Xabarni o'chirishda xatolik: {e}")
    return wrapper


# Buttonlar hammasi . . .

def adminga():
  key = InlineKeyboardMarkup()
  key.add(InlineKeyboardButton(text="Admin bo'lmoqchiman", url="t.me/pyfotuz"))
  return key

def dub_btn():
  btn = InlineKeyboardMarkup()
  btn.add(InlineKeyboardButton(text="📝 Yozish", url="http://t.me/pyfotuz?text=🍃Assalomualaykum%20men%20Dublyaj%20gruhga%20qoshilmoqchiman"))
  return btn


def group_btn():
  btn = InlineKeyboardMarkup(row_width=2)
  btn.add(InlineKeyboardButton(text="Pymovie Group", url="t.me/pymovie_group"))
  return btn

def main_btn():
    btn = InlineKeyboardMarkup()
    b1 = InlineKeyboardButton(text="🪼 Kanalimiz",url='t.me/pymoviee')
    b2 = InlineKeyboardButton(text="⌂ Home", callback_data='home')
    btn.row(b1,b2)
    return btn
# start buttonlar

def main_menu():
    btn = InlineKeyboardMarkup(row_width=2)
    b1 = InlineKeyboardButton(text="🧩 Web ilova",url='https://t.me/pymovibot?startapp')
    b2 = InlineKeyboardButton(text="🔍 Film qidirish", switch_inline_query_current_chat="")
    b3 = InlineKeyboardButton(text="📣 E'lonlar", callback_data='news')
    b4 = InlineKeyboardButton(text="ℹ️ Qo'llanma", web_app=types.WebAppInfo(url='https://pult.serv00.net/'))
    b5 = InlineKeyboardButton(text="»»»", callback_data='next_page')
    btn.add(b1, b2)
    btn.add(b3)
    btn.add(b4)
    return btn


# admin panel reply keyboard
def admin_panel():
  key = ReplyKeyboardMarkup(resize_keyboard=True,input_field_placeholder='Admin paneli')
  key.add(
    KeyboardButton("📺 Seriallar"),
    KeyboardButton("➕ Serial qo'shish"))
  key.add(
    KeyboardButton("✉ Oddiy xabar"),
    KeyboardButton("✉ Forward xabar"),
  )
  key.add(
      KeyboardButton("📊 Statistika"),
      KeyboardButton("📣 E'lonlar")
  )
  key.add(
      KeyboardButton("🎴 Kanallarni boshqarish")
  )
  return key

# Barcha buttonlar tugadi . . .

# group funksyasi for text
grmsg = """
 @pymovie_groupga<b> ɢᴀ ǫᴏ'sʜɪʟᴅɪɴɢɪᴢ ✅:

 ▫️ ɢᴜʀᴜʜɢᴀ ʜᴀʀ xɪʟ ʀᴇᴋʟᴀᴍᴀʟᴀʀ ʀᴇғᴇʀᴀʟ ʜᴀᴠᴏʟᴀʟᴀʀ ʏᴜʙᴏʀᴍᴀɴɢ !

 ▫️ ᴏʀᴛɪǫᴄʜᴀ ᴄʜᴀᴛ ǫɪʟᴍᴀɴɢ ғᴀǫᴀᴛ ᴋᴇʀᴀᴋʟɪ ʜᴀʙᴀʀ ʏᴏᴢɪɴɢ !

 ▫️ ʙɪʀ ʙɪʀɪɴɢɪᴢɴɪ ʜᴜʀᴍᴀᴛ ǫʟɪɴɢ !

📛 ʏᴜǫᴏʀɪᴅᴀɢɪ ǫᴏʏᴅᴀʟᴀʀᴅᴀɴ ʙɪʀɪɴɪ ʙᴜᴢsᴀɴɢɪᴢ ʙʟᴏᴋ ʏᴏᴋɪ ᴍᴜᴛᴇ ǫɪʟɪɴᴀsɪᴢ</b>
"""




def new_serial(msg):
    cid = msg.chat.id
    if msg.text == "Cancel":
        return bot.reply_to(msg, "<b>Bekor qilindi!</b>", reply_markup=admin_panel(), parse_mode='HTML')

    try:
        file_id = msg.photo[-1].file_id
        text = msg.caption.replace("'", "’") if msg.caption else "No name"
    except Exception:
        return bot.reply_to(msg, "⚠️ Rasm yuborishingiz kerak!", parse_mode='HTML')

    # Telegramdan rasm yuklash
    file_url = f"https://api.telegram.org/file/bot{bot.token}/{bot.get_file(file_id).file_path}"
    local_filename = f"temp_{file_id}.jpg"
    with open(local_filename, 'wb') as f:
        f.write(requests.get(file_url).content)

    # imgbb'ga yuklash
    resp = requests.post(
        "https://api.imgbb.com/1/upload",
        data={'key': IMGBB_API_KEY},
        files={'image': open(local_filename, 'rb')}
    ).json()
    os.remove(local_filename)

    if not resp.get('success'):
        return bot.reply_to(msg, "⚠️ imgbb yuklashda xatolik", parse_mode='HTML')

    photo_url = resp['data']['url']

    # DB ga yozish
    conn = get_connection()
    try:
        conn.execute("INSERT INTO serial(name, file_id, photo_url) VALUES(?, ?, ?)", (text, file_id, photo_url))
        conn.commit()
    finally:
        conn.close()

    bot.send_photo(cid, file_id, caption=f"<b>✅ Yangi serial qo‘shildi!</b>\n📎 URL: {photo_url}",
                   reply_markup=admin_panel(), parse_mode='HTML')
    



# ------ Qidiruv funksyasi --------

def search_series(series_name=None):
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT id, name, photo_url FROM serial")
        all_series = cursor.fetchall()
    finally:
        conn.close()

    results = []

    if not series_name:
        for row in all_series[:50]:
            results.append({
                'id': row[0],
                'name': row[1],
                'score': 100,
                'photo_url': row[2] or DEFAULT_IMAGE
            })
    else:
        series_dict = {row[1]: {'id': row[0], 'photo_url': row[2]} for row in all_series}
        matches = process.extract(series_name, series_dict.keys(), limit=20, scorer=fuzz.partial_ratio)

        for name, score, _ in matches:
            if score > 60:
                results.append({
                    'id': series_dict[name]['id'],
                    'name': name,
                    'score': score,
                    'photo_url': series_dict[name]['photo_url'] or DEFAULT_IMAGE
                })

    return results or [{'id': None, 'name': 'No match found', 'score': 0, 'photo_url': None}]

def oddiy_xabar(msg):
    success = 0
    error = 0

    # DB dan chat_id larni olish
    conn = get_connection()
    try:
        cursor = conn.cursor()
        users = cursor.execute("SELECT chat_id FROM users").fetchall()
    finally:
        conn.close()

    for user in users:
        chat_id = user[0]
        try:
            bot.copy_message(chat_id=chat_id, from_chat_id=msg.chat.id, message_id=msg.message_id)
            success += 1
            time.sleep(0.5)  # Flood limit oldini olish
        except Exception as e:
            print(f"Xatolik {chat_id} ga yuborishda: {e}")
            error += 1
            # Agar foydalanuvchi botni bloklagan bo‘lsa, users jadvalidan o‘chirib tashlash
            if "bot was blocked by the user" in str(e):
                conn = get_connection()
                try:
                    conn.execute("DELETE FROM users WHERE chat_id = ?", (chat_id,))
                    conn.commit()
                finally:
                    conn.close()
            else:
                # Retry urinish
                time.sleep(1)
                try:
                    bot.copy_message(chat_id=chat_id, from_chat_id=msg.chat.id, message_id=msg.message_id)
                    success += 1
                    error -= 1
                except Exception as retry_error:
                    print(f"Qayta urinish muvaffaqiyatsiz {chat_id}: {retry_error}")

    # Adminlarga natijalarni yuborish
    for admin_id in ADMIN_ID:
        bot.send_message(
            admin_id,
            f"<b>Xabar yuborildi!</b>\n\n✅ Yuborildi: {success}\n❌ Yuborilmadi: {error}",
            parse_mode='HTML'
        )


def forward_xabar(msg):
    success = 0
    error = 0

    # DB dan chat_id larni olish
    conn = get_connection()
    try:
        cursor = conn.cursor()
        users = cursor.execute("SELECT chat_id FROM users").fetchall()
    finally:
        conn.close()

    for user in users:
        chat_id = user[0]
        try:
            bot.forward_message(chat_id, ADMIN_ID[0], msg.message_id)
            success += 1
            time.sleep(0.5)  # Flood limit oldini olish
        except Exception as e:
            print(f"Xatolik {chat_id} ga yuborishda: {e}")
            error += 1
            if "bot was blocked by the user" in str(e):
                conn = get_connection()
                try:
                    conn.execute("DELETE FROM users WHERE chat_id = ?", (chat_id,))
                    conn.commit()
                finally:
                    conn.close()

    # Natijani adminlarga yuborish
    for admin_id in ADMIN_ID:
        bot.send_message(
            admin_id,
            f"<b>Xabar yuborildi!</b>\n\n✅ Yuborildi: {success}\n❌ Yuborilmadi: {error}",
            reply_markup=admin_panel(),
            parse_mode='HTML'
        )


def generate_admin_panel():
    keyboard = InlineKeyboardMarkup(row_width=1)
    channels = get_channels()
    if channels:
        for channel in channels:
            keyboard.add(InlineKeyboardButton(f"{channel[1]} ({channel[2]})", callback_data="no_action"))
    else:
        keyboard.add(InlineKeyboardButton("❌ Kanallar mavjud emas.", callback_data="no_action"))
    
    keyboard.add(
        InlineKeyboardButton("➕ Kanal qo'shish", callback_data="add_channel"),
        InlineKeyboardButton("❌ Kanal o'chirish", callback_data="delete_channel")
    )
    return keyboard

# ------ Kanal o'chirish tugmalari --------
def generate_delete_buttons():
    keyboard = InlineKeyboardMarkup(row_width=1)
    channels = get_channels()
    for channel in channels:
        keyboard.add(InlineKeyboardButton(channel[1], callback_data=f"delete_{channel[0]}"))
    keyboard.add(InlineKeyboardButton("🔙 Ortga", callback_data="back_to_admin"))
    return keyboard

# ------ Kanalga qo'shilish tugmalari --------
def generate_join_key():
    keyboard = InlineKeyboardMarkup(row_width=1)
    channels = get_channels()
    for channel in channels:
        keyboard.add(InlineKeyboardButton(channel[1], url=channel[2]))
    keyboard.add(InlineKeyboardButton('✅ Tasdiqlash', callback_data="member"))
    return keyboard

# ------ Foydalanuvchi kanalga a'zo ekanligini tekshirish --------
def join(user_id):
    channels = get_channels()
    for channel in channels:
        try:
            channel_url = channel[2]
            channel_username = channel_url.split('/')[-1]
            if not channel_username.startswith('@'):
                channel_username = '@' + channel_username

            member = bot.get_chat_member(channel_username, user_id)

            if member.status not in ['member', 'creator', 'administrator']:
                bot.send_message(
                    user_id,
                    "👋 <b>Assalomu alaykum!</b>\n\n"
                    "Botdan foydalanish uchun quyidagi kanallarga a'zo bo'ling va "
                    "'✅ Tasdiqlash' tugmasini bosing.",
                    parse_mode='HTML',
                    reply_markup=generate_join_key()
                )
                return False
        except Exception as e:
            bot.send_message(
                OWNER_ID,
                f"Kanal a'zolikni tekshirishda xatolik: {str(e)}"
            )
            return False
    return True