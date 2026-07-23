import re
import bcrypt
import os
import pymysql

def is_password_valid(password: str) -> bool:
    """
    Memvalidasi kata sandi berdasarkan 3 aturan dasar SQA:
    1. Minimal 8 karakter
    2. Mengandung minimal 1 huruf kapital
    3. Mengandung minimal 1 angka
    """
    if len(password.strip()) < 8:
        return False
    if not any(char.isupper() for char in password):
        return False
    if not any(char.isdigit() for char in password):
        return False
    return True

def is_email_valid(email: str) -> bool:
    """
    Memvalidasi format alamat email menggunakan Regular Expression.
    """
    pattern = r"^[\w\.-]+@[\w\.-]+\.\w+$"
    return bool(re.match(pattern, email))

def hash_password(password: str) -> str:
    """
    Mengenkripsi password menggunakan bcrypt.
    """
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
    return hashed.decode('utf-8')

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Memverifikasi password dengan hash bcrypt.
    """
    return bcrypt.checkpw(plain_password.encode('utf-8'), hashed_password.encode('utf-8'))

def simpan_user_ke_db(email: str, hashed_password: str) -> bool:
    """
    Menyimpan akun user ke MySQL menggunakan kredensial dari environment variable.
    """
    host = os.getenv("DB_HOST", "127.0.0.1")
    port = int(os.getenv("DB_PORT", 3306))
    user = os.getenv("DB_USER", "root")
    password = os.getenv("DB_PASSWORD", "root")
    db_name = os.getenv("DB_NAME", "test_db")

    try:
        connection = pymysql.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            database=db_name,
            cursorclass=pymysql.cursors.DictCursor
        )
        with connection.cursor() as cursor:
            sql = "INSERT INTO users (email, password) VALUES (%s, %s)"
            cursor.execute(sql, (email, hashed_password))
        connection.commit()
        return True
    except Exception as e:
        print(f"Database error: {e}")
        return False
    finally:
        if 'connection' in locals() and connection.open:
            connection.close()
