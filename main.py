# main.py | kutubxonalar

from telebot import types
from config import *
import time
import os
from datetime import  datetime, timedelta
from database import *
import random
import traceback
from telebot import types
from telebot.types import Message , InlineKeyboardMarkup, InlineKeyboardButton , ChatPermissions
from telebot.types import Message
import threading


def only_owner(func):
    def wrapper(message):
        chat_id = message.chat.id
        message_id = message.message_id  # Foydalanuvchi yuborgan xabar ID'si

        if message.from_user.id == OWNER_ID:
            return func(message)  # Agar bot egasi bo'lsa, asosiy funksiya bajariladi
        else:
            # Foydalanuvchi ruxsatsiz buyruq bergan xabarni o'chirish
            bot.delete_message(chat_id, message_id)

    return wrapper

def start(msg):
    cid = msg.chat.id
    text = msg.text
    bot.send_chat_action(cid, 'typing')
    url = "https://ibb.co/5sQmCZQ"
    bot.send_photo(cid, url,caption=f"""
😊 <b>Salom  pymovie.uz ga hush kelibsiz</b>

<i>✨ Menga shunchaki Film kodini , nomini yuboring yoki
pastdagi tugmalardan ham foydalanish mumkin...</i>""", reply_markup=main_menu())
    

conn.commit()

# start message
@bot.message_handler(commands=['start'])
@private_chat_only
def welcome(msg):
    cid = msg.chat.id
    text = msg.text

    kl = bot.send_message(cid, f"𝘗𝘙𝘌𝘚𝘚 ➺ /start ....")

    # --- Foydalanuvchini darhol qo'shish ---
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT 1 FROM users WHERE chat_id=?", (cid,))
        if cursor.fetchone() is None:
            cursor.execute("INSERT INTO users(chat_id) VALUES(?)", (cid,))
            conn.commit()
    finally:
        cursor.close()
        conn.close()

    start_param = text.split(' ')[1] if len(text.split(' ')) > 1 else ''

    if start_param == 'dub':
        btn = InlineKeyboardMarkup(row_width=2)
        btn.add(InlineKeyboardButton(text="❕Roziman", callback_data="roziman"))
        bot.delete_message(cid, kl.message_id)
        bot.send_photo(cid, photo="https://telegra.ph/file/e5cab8e289b28061ad5b1.jpg",
                       caption=dub_text, reply_markup=btn)
        return

    elif start_param == 'admin':
        bot.delete_message(cid, kl.message_id)
        bot.send_message(cid, admin_text, reply_markup=adminga())
        return

    elif start_param == 'info':
        bot.delete_message(cid, kl.message_id)
        info(msg)
        return

    elif text == '/start' and len(text) == 6:
        bot.delete_message(cid, kl.message_id)
        start(msg)
        return

    elif text.split(" ")[0] and len(text) > 5:
        code = text.split(" ")[1]
        if 's' in code and join(cid):
            code = code.replace("s", "")
            conn = get_connection()
            cursor = conn.cursor()
            try:
                cursor.execute("SELECT * FROM serial WHERE id=?", (code,))
                all_serial = cursor.fetchone()
                if all_serial:
                    name = all_serial[1]
                    cursor.execute("SELECT * FROM movies WHERE serial=?", (name,))
                    movies_list = cursor.fetchall()
            finally:
                cursor.close()
                conn.close()

            c = 0
            key = InlineKeyboardMarkup(row_width=4)
            buttons = []
            for movie in movies_list:
                c += 1
                buttons.append(InlineKeyboardButton(text=f"{c}", callback_data=f'yukla-{movie[0]}'))
            key.add(*buttons)

            bot.delete_message(cid, kl.message_id)
            sent = bot.send_photo(cid, photo=all_serial[2],
                                  caption=f"<b>#{name} \n\n🎬 Qisimlar: {len(movies_list)}</b>",
                                  reply_markup=key)
            bot.pin_chat_message(cid, sent.message_id)

def info(msg):
    try:
        # Xabarni foydalanuvchiga yuborish
        bot.copy_message(chat_id=msg.chat.id, from_chat_id=-1002310865207, message_id=5)
    except Exception as e:
        bot.reply_to(msg, f"Xatolik yuz berdi: {e}")



@bot.callback_query_handler(func=lambda call: call.data == "home")
def home_callback(call):
    try:
        bot.answer_callback_query(call.id)

        bot.delete_message(call.message.chat.id, call.message.message_id)

        start(call.message)
    except Exception as e:
        print(f"Xato yuz berdi: {e}")


@bot.message_handler(func=lambda message: message.text == "📣 E'lonlar")
@only_owner
def news_handler(message):
 
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("Yangi e'lon qo'shish", callback_data="add_announcement"))
    markup.add(types.InlineKeyboardButton("E'lonlarni o'chirish", callback_data="delete_announcement"))
    bot.send_message(message.chat.id, "E'lonlarni boshqarish bo'limi", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data == "add_announcement")
def add_announcement(call):
    bot.send_message(call.message.chat.id, "E'lon uchun rasm URL yuboring:")
    bot.register_next_step_handler(call.message, get_photo_url)

def get_photo_url(message):
    photo_url = message.text
    bot.send_message(message.chat.id, "E'lon matnini markdown formatda yuboring:")
    bot.register_next_step_handler(message, get_text, photo_url)

def get_text(message, photo_url):
    text = message.text
    bot.send_message(message.chat.id, "Tugma nomini yuboring:")
    bot.register_next_step_handler(message, get_button_name, photo_url, text)

def get_button_name(message, photo_url, text):
    button_name = message.text
    bot.send_message(message.chat.id, "Tugma URL yuboring:")
    bot.register_next_step_handler(message, save_announcement, photo_url, text, button_name)

def save_announcement(message, photo_url, text, button_name):
    """E'lonni database-ga saqlash va foydalanuvchiga tasdiq yuborish"""
    button_url = message.text
    date_added = datetime.now().strftime("%Y-%m-%d")
    
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO announcements (photo_url, text, button_name, button_url, date_added) "
            "VALUES (?, ?, ?, ?, ?)",
            (photo_url, text, button_name, button_url, date_added)
        )
        conn.commit()
        bot.send_message(message.chat.id, "✅ E'lon muvaffaqiyatli saqlandi!")
    except Exception as e:
        print(f"[DB ERROR] {e}")
        bot.send_message(message.chat.id, f"⚠️ E'lon saqlashda xatolik yuz berdi:\n{e}")
    finally:
        cursor.close()
        conn.close()


@bot.callback_query_handler(func=lambda call: call.data == "delete_announcement")
def delete_announcement(call):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT id, text FROM announcements")
        announcements = cursor.fetchall()
        if not announcements:
            bot.send_message(call.message.chat.id, "Hech qanday e'lon topilmadi.")
            return

        markup = types.InlineKeyboardMarkup()
        for ann in announcements:
            markup.add(types.InlineKeyboardButton(ann[1][:30], callback_data=f"dell_{ann[0]}"))

        bot.edit_message_text("O'chirish uchun e'lonni tanlang:",
                              call.message.chat.id, call.message.message_id, reply_markup=markup)
    finally:
        cursor.close()
        conn.close()


@bot.callback_query_handler(func=lambda call: call.data.startswith("dell_"))
def confirm_delete(call):
    announcement_id = int(call.data.split("_")[1])
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM announcements WHERE id = ?", (announcement_id,))
        conn.commit()
        bot.edit_message_text("✅ E'lon muvaffaqiyatli o'chirildi!",
                              call.message.chat.id, call.message.message_id)
    finally:
        cursor.close()
        conn.close()


# --- E'lonlarni ko'rsatish ---
@bot.callback_query_handler(func=lambda call: call.data == "news")
def view_announcements(call):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT * FROM announcements")
        announcements = cursor.fetchall()
        if not announcements:
            bot.send_message(call.message.chat.id, "Hozircha e'lonlar mavjud emas.")
            return

        for ann in announcements:
            cursor.execute("SELECT 1 FROM user_reactions WHERE user_id=? AND announcement_id=?",
                           (call.from_user.id, ann[0]))
            if not cursor.fetchone():
                cursor.execute("UPDATE announcements SET views=views+1 WHERE id=?", (ann[0],))
                cursor.execute("INSERT INTO user_reactions(user_id, announcement_id, reaction) VALUES(?, ?, NULL)",
                               (call.from_user.id, ann[0]))
                conn.commit()

            markup = types.InlineKeyboardMarkup()
            markup.add(types.InlineKeyboardButton(ann[3], url=ann[4]))
            markup.add(
                types.InlineKeyboardButton(f"❤️ {ann[7]}", callback_data=f"love_{ann[0]}"),
                types.InlineKeyboardButton(f"🔥 {ann[8]}", callback_data=f"fire_{ann[0]}"),
                types.InlineKeyboardButton(f"⚡️ {ann[9]}", callback_data=f"lightning_{ann[0]}"),
                types.InlineKeyboardButton(f"🌼 {ann[10]}", callback_data=f"flower_{ann[0]}")
            )
            markup.add(types.InlineKeyboardButton("⌂ Home", callback_data="home"))

            caption = f"{ann[2]}\n\n📅 : {ann[5]} | 👁 {ann[6]}"
            bot.edit_message_media(
                chat_id=call.message.chat.id,
                message_id=call.message.message_id,
                media=types.InputMediaPhoto(media=ann[1], caption=caption, parse_mode="Markdown"),
                reply_markup=markup
            )
    finally:
        cursor.close()
        conn.close()


def generate_announcement_markup(announcement):
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton(announcement[3], url=announcement[4]))

    # Reaksiyalar tugmalarini bitta qatorda joylashtirish
    reactions = [
        types.InlineKeyboardButton(f"❤️ {announcement[7]}", callback_data=f"love_{announcement[0]}"),
        types.InlineKeyboardButton(f"🔥 {announcement[8]}", callback_data=f"fire_{announcement[0]}"),
        types.InlineKeyboardButton(f"⚡️ {announcement[9]}", callback_data=f"lightning_{announcement[0]}"),
        types.InlineKeyboardButton(f"🌼 {announcement[10]}", callback_data=f"flower_{announcement[0]}"),
    ]
    
    # Qatorga joylashadi
    markup.add(*reactions)

    markup.add(types.InlineKeyboardButton(" ⌂ Home", callback_data="home"))
    return markup



def update_announcement_message(call, announcement):
    caption = (
        f"{announcement[2]}\n\n"
        f"📅 : {announcement[5]} | 👁 {announcement[6]}\n"
    )
    markup = generate_announcement_markup(announcement)
    bot.edit_message_media(
        chat_id=call.message.chat.id,
        message_id=call.message.message_id,
        media=types.InputMediaPhoto(
            media=announcement[1],
            caption=caption,
            parse_mode="Markdown"
        ),
        reply_markup=markup
    )
    


@bot.callback_query_handler(func=lambda call: any(call.data.startswith(r) for r in ["love_", "fire_", "lightning_", "flower_"]))
def reaction_handler(call):
    reaction_type, announcement_id = call.data.split("_")
    announcement_id = int(announcement_id)

    conn = get_connection()
    cursor = conn.cursor()
    try:
        # Mavjud reaksiyani tekshirish
        cursor.execute(
            "SELECT reaction FROM user_reactions WHERE user_id=? AND announcement_id=?",
            (call.from_user.id, announcement_id)
        )
        existing = cursor.fetchone()

        if existing and existing[0] is not None:
            if existing[0] == reaction_type:
                bot.answer_callback_query(call.id, "Siz bu reaksiyani allaqachon tanlagansiz!")
                return
            # Eski reaksiyani kamaytirish
            cursor.execute(
                f"UPDATE announcements SET {existing[0]}s = {existing[0]}s - 1 WHERE id=?",
                (announcement_id,)
            )

        # Yangi reaksiyani oshirish
        cursor.execute(
            f"UPDATE announcements SET {reaction_type}s = {reaction_type}s + 1 WHERE id=?",
            (announcement_id,)
        )

        # user_reactions jadvalini yangilash
        cursor.execute(
            "REPLACE INTO user_reactions (user_id, announcement_id, reaction) VALUES (?, ?, ?)",
            (call.from_user.id, announcement_id, reaction_type)
        )
        conn.commit()

        # Yangilangan e'lonni olish
        cursor.execute("SELECT * FROM announcements WHERE id=?", (announcement_id,))
        updated_announcement = cursor.fetchone()

        # E'lon xabarini yangilash
        update_announcement_message(call, updated_announcement)

        bot.answer_callback_query(call.id, "Reaksiya qabul qilindi!")
    finally:
        cursor.close()
        conn.close()



@bot.message_handler(func=lambda message: message.text == "🎴 Kanallarni boshqarish")
@only_owner
def channel_management(message):
    channels = get_channels()  # safe connection ichida olinadi
    if channels:
        text = "📋 <b>Mavjud kanallar:</b>\n" + "\n".join(f"• {ch[1]} ({ch[2]})" for ch in channels)
    else:
        text = "❌ Kanallar mavjud emas."
    
    bot.send_message(
        message.chat.id,
        text,
        parse_mode='HTML',
        reply_markup=generate_admin_panel()
    )


@bot.callback_query_handler(func=lambda call: call.data == "add_channel")
def ask_for_channel_info(call):
    bot.edit_message_text(
        "Kanal nomini yuboring:",
        chat_id=call.message.chat.id,
        message_id=call.message.message_id
    )
    bot.register_next_step_handler(call.message, get_channel_name)

def get_channel_name(message):
    channel_name = message.text
    bot.send_message(message.chat.id, "Kanal URLni yuboring:")
    bot.register_next_step_handler(message, get_channel_url, channel_name)

def get_channel_url(message, channel_name):
    channel_url = message.text
    try:
        add_channel(channel_name, channel_url)
        bot.send_message(
            message.chat.id,
            "✅ Kanal muvaffaqiyatli qo'shildi!",
            reply_markup=generate_admin_panel()
        )
    except ValueError as e:
        bot.send_message(message.chat.id, f"❌ Xato: {str(e)}")

@bot.callback_query_handler(func=lambda call: call.data == "delete_channel")
def ask_for_channel_deletion(call):
    bot.edit_message_text(
        "O'chiriladigan kanalni tanlang:",
        chat_id=call.message.chat.id,
        message_id=call.message.message_id,
        reply_markup=generate_delete_buttons()
    )

@bot.callback_query_handler(func=lambda call: call.data.startswith("delete_"))
def delete_selected_channel(call):
    channel_id = int(call.data.split("_")[1])
    delete_channel(channel_id)
    bot.edit_message_text(
        "✅ Kanal muvaffaqiyatli o'chirildi!",
        chat_id=call.message.chat.id,
        message_id=call.message.message_id,
        reply_markup=generate_admin_panel()
    )

@bot.callback_query_handler(func=lambda call: call.data == "back_to_admin")
def back_to_admin_panel(call):
    channel_management(call.message)


#kodli qidiruv tugadi

@bot.message_handler(func=lambda message: message.text.isdigit())
def serial_search(msg):
    cid = msg.chat.id
    reply_to_id = msg.reply_to_message.message_id if msg.reply_to_message else msg.message_id
    serial_id = int(msg.text)

    # --- Group va supergroup uchun ---
    if msg.chat.type in ['group', 'supergroup']:
        serial = execute_query("SELECT * FROM serial WHERE id=?", (serial_id,), fetch=True)
        if serial:
            name, image = serial[0][1], serial[0][2]
            btn = InlineKeyboardMarkup(row_width=1)
            btn.add(InlineKeyboardButton("👀 Tomosha qilish", url=f"https://t.me/pymovibot?start=s{serial_id}"))
            bot.send_photo(cid, photo=image, caption=f"<b>[✨] : {name}</b>", reply_markup=btn, reply_to_message_id=reply_to_id)
        return

    # --- Private chat uchun ---
    if msg.chat.type == 'private' and join(cid):
        serial = execute_query("SELECT * FROM serial WHERE id=?", (serial_id,), fetch=True)
        if not serial:
            bot.reply_to(msg, f"😢 <code>{serial_id}</code><b> kodga tegishli film topilmadi 😢\nBoshqa kodni yoki film nomini kiritib ko'ring...</b>", reply_markup=main_btn())
            return

        name, image = serial[0][1], serial[0][2]
        movies = execute_query("SELECT * FROM movies WHERE serial=?", (name,), fetch=True)
        key = InlineKeyboardMarkup(row_width=4)
        key.add(*[InlineKeyboardButton(text=f"{i+1}", callback_data=f'yukla-{m[0]}') for i, m in enumerate(movies)])
        bot.delete_message(cid, msg.message_id)
        sent = bot.send_photo(cid, photo=image, caption=f"<b>[✨] : {name} \n\n🎬 Qisimlar: {len(movies)}</b>", reply_markup=key)
        bot.pin_chat_message(cid, sent.message_id)






# .terms buyrug'i
@bot.message_handler(commands=['terms'])
@only_owner
def send_terms(message):
    if message.reply_to_message:
        user_id = message.reply_to_message.from_user.id
        chat_id = message.chat.id
        terms_text = grmsg

        # Gruhda reply qilish va foydalanuvchini mute qilish
        bot.reply_to(message.reply_to_message, "Sizga shartlar yuborildi. Shaxsiy chatda ularni qabul qilishingiz kerak.")
        bot.restrict_chat_member(chat_id, user_id, can_send_messages=False)

        # Shaxsiy chatda shartlarni yuborish
        markup = types.InlineKeyboardMarkup()
        button = types.InlineKeyboardButton(text="Agree", callback_data=f"agree_{chat_id}_{user_id}")
        markup.add(button)
        bot.send_message(user_id, terms_text, reply_markup=markup)
    else:
        bot.reply_to(message, "Iltimos, foydalanuvchiga reply qiling.")

@bot.callback_query_handler(func=lambda call: call.data.startswith("agree_"))
def agree_terms(call):
    data = call.data.split("_")
    chat_id = int(data[1])
    user_id = int(data[2])
    bot.send_message(chat_id, "Foydalanuvchi shartlarga rozi bo'ldi.")
    bot.restrict_chat_member(chat_id, user_id, can_send_messages=True)
    bot.send_message(user_id, "Shartlarga rozilik bildirdingiz. Endi gruhda yozishingiz mumkin.")



# group funksyasi
@bot.message_handler(content_types=['new_chat_members'])
def greet_new_members(message):
    for new_member in message.new_chat_members:
        bot.send_message(new_member.id, grmsg,reply_markup=group_btn())

        bot.delete_message(chat_id=message.chat.id, message_id=message.message_id)




# Xabarni o'chirish uchun yordamchi funksiya
def delete_message_later(chat_id, message_id, delay=5):
    """Xabarni belgilangan sekunddan keyin o'chiradi"""
    def delete():
        time.sleep(delay)
        try:
            bot.delete_message(chat_id, message_id)
        except:
            pass
    threading.Thread(target=delete).start()


@bot.message_handler(func=lambda m: m.text and m.text.startswith('/qidiruv'))
def janr_search(msg):
    cid = msg.chat.id
    reply_to_id = msg.reply_to_message.message_id if msg.reply_to_message else msg.message_id
    query = msg.text.replace('/qidiruv', '', 1).strip().lower()

    if not query:
        warning = bot.send_message(cid, "Qidiruv buyrug'idan so'ng matn kiriting: /qidiruv yozgi tunel",
                                   reply_to_message_id=reply_to_id)
        delete_message_later(cid, warning.message_id)
        return

    # Bazadan mos seriallarni olish
    serials = execute_query(
        "SELECT id, name FROM serial WHERE name LIKE ? LIMIT 8",
        ('%' + query + '%',), fetch=True
    )

    if not serials:
        warning = bot.send_message(cid, "Afsus, siz izlagan serial topilmadi.",
                                   reply_to_message_id=reply_to_id)
        delete_message_later(cid, warning.message_id)
        return

    # Javob matni va inline tugmalar
    response_text = "*🔍 Qidiruv natijalari:*\n\n"
    buttons = []
    for idx, (serial_id, serial_name) in enumerate(serials, start=1):
        response_text += f"{idx}» [{serial_name[:30]}](https://t.me/pymovibot?start=s{serial_id})\n"
        buttons.append(InlineKeyboardButton(f"{idx} ✨", url=f"https://t.me/pymovibot?start=s{serial_id}"))

    markup = InlineKeyboardMarkup(row_width=3)
    markup.add(*buttons)
    markup.add(InlineKeyboardButton("🔍 Inline rejimda qidirish", switch_inline_query=""))

    bot.send_photo(cid,
                   photo="https://telegra.ph/file/b606eb049d503c5d3d2fc.jpg",
                   caption=response_text,
                   parse_mode="Markdown",
                   reply_markup=markup,
                   reply_to_message_id=reply_to_id)





from database import search_series
import telebot

@bot.inline_handler(func=lambda q: True)
def inline_search(inline_query):
    try:
        query = inline_query.query.strip() or None
        search_results = search_series(query)

        # Natija topilmasa
        if not search_results or (len(search_results) == 1 and search_results[0]['id'] is None):
            return bot.answer_inline_query(
                inline_query.id,
                [
                    telebot.types.InlineQueryResultArticle(
                        id='0',
                        title='📛 Siz izlagan film topilmadi',
                        input_message_content=telebot.types.InputTextMessageContent(
                            message_text="📛 Kino topilmadi."
                        )
                    )
                ],
                cache_time=1
            )

        # Inline natijalarni tayyorlash
        results = []
        for series in search_results:
            results.append(
                telebot.types.InlineQueryResultArticle(
                    id=str(series['id']),
                    title=series['name'],
                    description=f"O'xshashlik: {series['score']}%",
                    input_message_content=telebot.types.InputTextMessageContent(
                        message_text=f"<b>🔍 Inline Qidiruv Natijasi:</b>\n\n"
                                     f"<b>Kino nomi:</b> <code>{series['name']}</code>\n"
                                     f"<a href='{series['photo_url']}'>&#8288;</a>",
                        parse_mode="HTML"
                    ),
                    reply_markup=telebot.types.InlineKeyboardMarkup().add(
                        telebot.types.InlineKeyboardButton(
                            text="👀 Tomosha qilish",
                            url=f"https://t.me/pymovibot?start=s{series['id']}"
                        )
                    ).row(
                        telebot.types.InlineKeyboardButton(
                            text="🔍 Qayta qidirish",
                            switch_inline_query=""
                        )
                    ),
                    thumbnail_url=series['photo_url']
                )
            )

        bot.answer_inline_query(inline_query.id, results, cache_time=1)

    except Exception as e:
        print("Inline qidiruv xatoligi:", e)




@bot.message_handler(content_types=['video'])
def add_video(msg):
    if msg.chat.id in ADMIN_ID:
        cid = msg.chat.id
        file_id = msg.video.file_id
        caption = msg.caption

        # File ID va Caption saqlash
        FILE_ID['id'] = file_id
        CAPTION['text'] = caption

        # Seriallar sonini aniqlash
        total_serials = len(cursor.execute("SELECT * FROM serial").fetchall())
        total_pages = (total_serials - 1) // 20 + 1  # Har bir sahifada 20 ta serial

        # Birinchi sahifani ko'rsatish
        show_serials_page(cid, 1, total_pages)


from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
from database import execute_query

def show_serials_page(chat_id, page, total_pages, message_id=None):
    page_size = 20
    start_index = (page - 1) * page_size

    # Seriallarni teskari tartibda olish
    serials_on_page = execute_query(
        "SELECT * FROM serial ORDER BY id DESC LIMIT ? OFFSET ?",
        (page_size, start_index),
        fetch=True
    )

    # Inline klaviatura
    key = InlineKeyboardMarkup()

    # Serial tugmalari
    for serial in serials_on_page:
        key.add(InlineKeyboardButton(text=serial[1], callback_data=f"newserial-{serial[0]}"))

    # Sahifa navigatsiyasi
    nav_buttons = []
    if page > 1:
        nav_buttons.append(InlineKeyboardButton("⬅️ Oldingi", callback_data=f"page-{page - 1}"))
    if page < total_pages:
        nav_buttons.append(InlineKeyboardButton("Keyingi ➡️", callback_data=f"page-{page + 1}"))
    if nav_buttons:
        key.add(*nav_buttons)

    # Xabarni jo'natish yoki yangilash
    text = f"📄 Sahifa {page}/{total_pages}\nSerialni tanlang:"
    if message_id:
        bot.edit_message_text(chat_id=chat_id, message_id=message_id, text=text, reply_markup=key)
    else:
        bot.send_message(chat_id, text, reply_markup=key)

@bot.callback_query_handler(func=lambda call: call.data.startswith("page-"))
def handle_page_change(call):
    cid = call.message.chat.id
    mid = call.message.message_id
    page = int(call.data.split('-')[1])

    # Umumiy seriallar sonini olish
    total_serials = len(execute_query("SELECT * FROM serial", fetch=True))
    total_pages = (total_serials - 1) // 20 + 1

    # Sahifani yangilash
    show_serials_page(cid, page, total_pages, message_id=mid)


from database import execute_query

@bot.message_handler(content_types=['text'])
def custom(msg):
    cid = msg.chat.id
    text = msg.text

    if text == '/panel' and cid in ADMIN_ID:
        bot.reply_to(msg, "<b>Admin panelga xush kelibsiz!</b>", reply_markup=admin_panel())
        return

    if text == "📊 Statistika":
        try:
            count_serial = execute_query("SELECT COUNT(id) FROM serial", fetch=True)[0][0]
            count_movie = execute_query("SELECT COUNT(id) FROM movies", fetch=True)[0][0]
            users = execute_query("SELECT COUNT(id) FROM users", fetch=True)[0][0]
            kino = execute_query("SELECT COUNT(id) FROM kino", fetch=True)[0][0]

            txt = f"""<b>
Bot statistikasi 📊

👤 Obunachilar: {users} ta  
📺 Seriallar: {count_serial} ta
🎬 Serial qismi: {count_movie} ta
🎥 Kino: {kino} ta
</b>
"""
            bot.send_message(cid, txt, parse_mode='HTML')
        except Exception as e:
            print("Statistika xatoligi:", e)


    if text=="✉ Oddiy xabar" and cid in ADMIN_ID:
      a = bot.send_message(cid,"<b>Xabar matnini kiriting: </b>")
      bot.register_next_step_handler(a,oddiy_xabar)
    elif text=="✉ Forward xabar" and cid in ADMIN_ID:
      a = bot.send_message(cid,"<b>Xabar matnini yuboring: </b>")
      bot.register_next_step_handler(a,forward_xabar)
    elif text=="➕ Serial qo'shish" and cid in ADMIN_ID:
      a = bot.send_message(cid,"<b>Seryal nomini yuboring!</b>")
      bot.register_next_step_handler(a,new_serial)       
    elif text=="📺 Seriallar" and cid in ADMIN_ID:
       show_serials_paged(bot, msg, page_number=1)
  except:
    pass

def show_serials_paged(bot, call_or_msg, page_number=1):
    page_size = 40
    offset = (page_number - 1) * page_size

    # Umumiy seriallar soni va sahifalar
    total_serials = execute_query("SELECT COUNT(*) FROM serial", fetch=True)[0][0]
    total_pages = (total_serials - 1) // page_size + 1

    # Sahifadagi seriallar
    serials = execute_query(
        "SELECT id, name FROM serial ORDER BY id DESC LIMIT ? OFFSET ?",
        (page_size, offset),
        fetch=True
    )

    key = InlineKeyboardMarkup()
    for serial in serials:
        key.add(InlineKeyboardButton(text=serial[1], callback_data=f"info-{serial[0]}"))

    # Navigatsiya tugmalari
    nav_buttons = []
    if page_number > 1:
        nav_buttons.append(InlineKeyboardButton("⬅️ Oldingi", callback_data=f"serial_page-{page_number - 1}"))
    if page_number < total_pages:
        nav_buttons.append(InlineKeyboardButton("Keyingi ⬇️", callback_data=f"serial_page-{page_number + 1}"))
    if nav_buttons:
        key.add(*nav_buttons)

    text = f"📺 *Seriallar ro'yxati* (sahifa {page_number}/{total_pages})"
    
    try:
        if hasattr(call_or_msg, 'message'):  # Callback query bo‘lsa
            bot.edit_message_text(
                chat_id=call_or_msg.message.chat.id,
                message_id=call_or_msg.message.message_id,
                text=text,
                reply_markup=key,
                parse_mode='Markdown'
            )
        else:  # Yangi xabar
            bot.reply_to(call_or_msg, text, reply_markup=key, parse_mode='Markdown')
    except Exception as e:
        print("Seriallar sahifa xatoligi:", e)



@bot.callback_query_handler(func=lambda call: call.data.startswith("serial_page-"))
def paginate_serials(call):
    try:
        page = int(call.data.split("-")[1])
        show_serials_paged(bot, call, page_number=page)
    except Exception as e:
        print("Sahifalashda xatolik:", e)


@bot.callback_query_handler(func=lambda call: True)
def handle_callback(call):
    cid = call.message.chat.id
    mid = call.message.message_id
    data = call.data

    try:
        # ---- Barcha kanallarga a'zo bo'lish ----
        if data == "member":
            if join(cid):
                bot.edit_message_text(
                    "<b>🙂 Barcha kanallarga obuna bo'ldingiz</b>\n\n"
                    "<i>Menga shunchali Film kodini yoki nomini yuboring yoki Bosh menyuga o'ting </i>",
                    chat_id=cid,
                    message_id=mid,
                    reply_markup=main_btn()
                )
            else:
                bot.answer_callback_query(
                    call.id,
                    "❌ Hali ham barcha kanalga a'zo bo'lmadingiz. Iltimos, barcha kanallarga a'zo bo'ling!",
                    show_alert=True
                )

        # ---- Kino qo'shish ----
        elif data == "solo":
            file_id = FILE_ID['id']
            caption = CAPTION['text'].replace("'", "||")
            last_id = cursor.execute("SELECT id FROM kino ORDER BY id DESC LIMIT 1").fetchone()
            code = last_id[0] + 1 if last_id else 1

            cursor.execute("INSERT INTO kino(file_id, caption) VALUES (?, ?)", (file_id, caption))
            conn.commit()

            bot.send_video(
                cid, video=file_id,
                caption=caption.replace("||", "'"),
                reply_markup=InlineKeyboardMarkup().add(
                    InlineKeyboardButton("📥 Yuklab olish", url=f"https://t.me/Pymovibot?start=f{code}"))
            )

        # ---- Serialga qo'shish ----
        elif "serial-" in data:
            serial_id = int(data.split("-")[1])
            bot.delete_message(cid, mid)

            file_id = FILE_ID['id']
            caption = CAPTION['text'].replace("'", "||")
            serial_name = cursor.execute("SELECT name FROM serial WHERE id=?", (serial_id,)).fetchone()[0]
            last_id = cursor.execute("SELECT id FROM movies ORDER BY id DESC LIMIT 1").fetchone()
            code = last_id[0] + 1 if last_id else 1

            cursor.execute(
                "INSERT INTO movies(file_id, caption, serial) VALUES (?, ?, ?)",
                (file_id, caption, serial_name)
            )
            conn.commit()

            bot.send_video(
                cid, video=file_id,
                caption=caption.replace("||", "'"),
                reply_markup=InlineKeyboardMarkup().add(
                    InlineKeyboardButton("📥 Yuklab olish", url=f"https://t.me/Pymovibot?start=s{serial_id}"))
            )

        # ---- Movie yuborish ----
        elif "yukla-" in data:
            movie_id = int(data.split("-")[1])
            movie = cursor.execute("SELECT file_id, caption FROM movies WHERE id=?", (movie_id,)).fetchone()
            bot.send_video(cid, video=movie[0], caption=movie[1].replace("||", "'"), protect_content=True)

        # ---- Serial info ----
        elif "info-" in data:
            serial_id = int(data.split("-")[1])
            serial = cursor.execute("SELECT * FROM serial WHERE id=?", (serial_id,)).fetchone()
            movies = cursor.execute("SELECT * FROM movies WHERE serial=?", (serial[1],)).fetchall()

            key = InlineKeyboardMarkup(row_width=4)
            buttons = [InlineKeyboardButton(f"🗑 {i+1}", callback_data=f"del-{m[0]}") for i, m in enumerate(movies)]
            key.add(*buttons)
            key.add(
                InlineKeyboardButton("❌ Serial", callback_data=f"remove-{serial_id}"),
                InlineKeyboardButton("Post share", callback_data=f"share-{serial_id}")
            )

            bot.send_photo(
                cid, photo=serial[2],
                caption=f"<b>🎥 Serial: {serial[1]}\n📥 Yuklash: https://t.me/Pymovibot?start=s{serial_id}\n🎬 Qisimlar: {len(movies)}\nkanal : @pymoviee</b>",
                reply_markup=key
            )

        # ---- Movie o'chirish ----
        elif "del-" in data:
            movie_id = int(data.split("-")[1])
            bot.delete_message(cid, mid)
            cursor.execute("DELETE FROM movies WHERE id=?", (movie_id,))
            conn.commit()
            show_serials_paged(bot, call)

        # ---- Serial o'chirish ----
        elif "remove-" in data:
            serial_id = int(data.split("-")[1])
            bot.delete_message(cid, mid)
            cursor.execute("DELETE FROM serial WHERE id=?", (serial_id,))
            conn.commit()
            show_serials_paged(bot, call)

        # ---- Serial post qilish ----
        elif "share-" in data:
            serial_id = int(data.split("-")[1])
            serial = cursor.execute("SELECT * FROM serial WHERE id=?", (serial_id,)).fetchone()
            channel_id = -1001840747143

            bot.send_chat_action(cid, 'upload_photo')
            bot.send_photo(
                channel_id, photo=serial[2],
                caption=f"""✌🏻 *Bugungi Kino Tavsiyamiz*
[─────────](https://t.me/Pymovibot?start=s{serial_id})
🎬 *Film nomi* » `{serial[1]}`
🎦 *Film kodi* » `{serial[0]}`
[─────────](https://t.me/Pymovibot?start=s{serial_id})

✨ pymovie.uz - *Eng sara filmlarni biz bilan ko'ring*""",
                reply_markup=InlineKeyboardMarkup().add(
                    InlineKeyboardButton("📥 ʏᴜᴋʟᴀʙ ᴏʟɪꜱʜ", url=f"https://t.me/Pymovibot?start=s{serial_id}")
                ).add(InlineKeyboardButton("🎬 Treyler", callback_data='trailer')),
                parse_mode='Markdown'
            )
            bot.delete_message(cid, mid)
            bot.send_message(cid, "<b>✅ Post kanalga yuborildi!</b>")

    except Exception as e:
        print("Callback xatolik:", e)



from flask import Flask, request

app = Flask(__name__)


@app.route("/webhook/no", methods=["POST"])
def webhook():
    try:
        json_str = request.get_data().decode("utf-8")
        update = telebot.types.Update.de_json(json_str)
        bot.process_new_updates([update])
    except Exception as e:
        err_text = f"❌ Webhook exception:\n<code>{e}</code>"
        print(err_text)
        traceback.print_exc()
        # Adminga xabar yuborish, xatolik bo'lsa ham logga yoziladi
        if ADMIN_ID:
            for admin in ADMIN_ID:
                try:
                    bot.send_message(admin, err_text)
                except Exception as send_err:
                    print(f"Xatolik adminga yuborishda: {send_err}")
    return "", 200

# --- Flask serverini ishga tushurish ---
if __name__ == "__main__":
    # Flaskni 0.0.0.0 host va 8008 portda ishga tushiramiz
    app.run(host="0.0.0.0", port=8008)