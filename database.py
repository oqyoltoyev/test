import sqlite3

DB_PATH = 'database.db'

def get_connection():
    """Har bir query uchun alohida connection ochadi"""
    return sqlite3.connect(DB_PATH, check_same_thread=False, isolation_level=None)

# --- Jadval yaratish ---
def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, chat_id INTEGER UNIQUE)")
        cursor.execute("CREATE TABLE IF NOT EXISTS serial(id INTEGER PRIMARY KEY, name TEXT, file_id TEXT)")
        cursor.execute("CREATE TABLE IF NOT EXISTS movies(id INTEGER PRIMARY KEY, file_id TEXT, caption TEXT, serial TEXT)")
        cursor.execute("CREATE TABLE IF NOT EXISTS kino(id INTEGER PRIMARY KEY, file_id TEXT, caption TEXT)")
        cursor.execute('''CREATE TABLE IF NOT EXISTS announcements (
            id INTEGER PRIMARY KEY,
            photo_url TEXT,
            text TEXT,
            button_name TEXT,
            button_url TEXT,
            date_added TEXT,
            views INTEGER DEFAULT 0,
            loves INTEGER DEFAULT 0,
            fires INTEGER DEFAULT 0,
            lightnings INTEGER DEFAULT 0,
            flowers INTEGER DEFAULT 0
        )''')
        cursor.execute('''CREATE TABLE IF NOT EXISTS user_reactions (
            user_id INTEGER,
            announcement_id INTEGER,
            reaction TEXT,
            PRIMARY KEY (user_id, announcement_id)
        )''')
        cursor.execute('''CREATE TABLE IF NOT EXISTS channels (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            url TEXT NOT NULL
        )''')
        conn.commit()
    finally:
        cursor.close()
        conn.close()

# --- Channels funksiyalari ---
def get_channels():
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute('SELECT * FROM channels')
        result = cursor.fetchall()
    finally:
        cursor.close()
        conn.close()
    return result

def add_channel(name, url):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute('INSERT INTO channels (name, url) VALUES (?, ?)', (name, url))
        conn.commit()
    except sqlite3.IntegrityError as e:
        raise ValueError(f"Kanalni qo'shishda xato yuz berdi: {e}")
    finally:
        cursor.close()
        conn.close()
    
def delete_channel(channel_id):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute('DELETE FROM channels WHERE id = ?', (channel_id,))
        conn.commit()
    finally:
        cursor.close()
        conn.close()

# --- Umumiy helper funksiyalar ---
def execute_query(sql, params=(), fetch=False):
    """Har qanday SQL query uchun safe helper"""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(sql, params)
        if fetch:
            result = cursor.fetchall()
        else:
            result = None
        conn.commit()
        return result
    finally:
        cursor.close()
        conn.close()
