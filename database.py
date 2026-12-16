import mysql.connector
from config import DB_CONFIG


def get_connection():
    return mysql.connector.connect(**DB_CONFIG)


def save_messages(session_id, messages):
    """Simpan beberapa pesan dalam satu transaksi.

    messages: daftar pasangan (sender, message), sender berisi 'user' atau 'bot'.
    Jika salah satu gagal, semuanya dibatalkan agar riwayat tidak tersimpan
    setengah (misalnya pesan user tersimpan tetapi jawaban bot tidak).
    """
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            query = "INSERT INTO chat_history (session_id, sender, message) VALUES (%s, %s, %s)"
            cursor.executemany(query, [(session_id, sender, message) for sender, message in messages])
        conn.commit()
    except mysql.connector.Error:
        conn.rollback()
        raise
    finally:
        conn.close()


def save_message(session_id, sender, message):
    save_messages(session_id, [(sender, message)])


def get_history(session_id, limit=20):
    limit = max(1, min(int(limit), 100))
    conn = get_connection()
    try:
        with conn.cursor(dictionary=True) as cursor:
            query = (
                "SELECT sender, message, created_at FROM chat_history "
                "WHERE session_id = %s ORDER BY created_at DESC, id DESC LIMIT %s"
            )
            cursor.execute(query, (session_id, limit))
            results = cursor.fetchall()
        return list(reversed(results))
    finally:
        conn.close()
