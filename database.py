import sqlite3
import json
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, 'history.db')

def init_db():
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS requests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT,
                filename TEXT,
                guest_count INTEGER,
                result_json TEXT
            )
        ''')
        conn.commit()
        conn.close()
        print(f"База данных создана: {DB_PATH}")
    except Exception as e:
        print(f"Ошибка при создании БД: {e}")

def save_history(result_data):
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO requests (timestamp, filename, guest_count, result_json)
            VALUES (?, ?, ?, ?)
        ''', (result_data['timestamp'], result_data['filename'], 
              result_data['guest_count'], json.dumps(result_data)))
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"Ошибка при сохранении: {e}")

def get_history(limit=100):
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('''
            SELECT timestamp, filename, guest_count, result_json 
            FROM requests 
            ORDER BY id DESC 
            LIMIT ?
        ''', (limit,))
        rows = cursor.fetchall()
        conn.close()
        
        result = []
        for r in rows:
            result.append({
                'timestamp': r[0],
                'filename': r[1],
                'guest_count': r[2],
                'result': json.loads(r[3])
            })
        return result
    except Exception as e:
        print(f"Ошибка при получении истории: {e}")
        return []

init_db()