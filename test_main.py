import os
import pymysql
import pytest

from main import is_password_valid, is_email_valid, hash_password, verify_password, simpan_user_ke_db


@pytest.mark.parametrize(
    "password, expected, deskripsi_sqa",
    [
        # --- POSITIVE TESTING ---
        (
            "ValidPass123",
            True,
            "Lulus: Memenuhi semua syarat (>=8, ada kapital, ada angka)",
        ),
        # --- NEGATIVE TESTING ---
        ("Pendek1", False, "Gagal: Hanya 7 karakter (Batas bawah Aturan 1)"),
        ("tanpakapital123", False, "Gagal: Tidak ada huruf besar (Aturan 2)"),
        ("TanpaAngkaSamaSekali", False, "Gagal: Tidak ada angka (Aturan 3)"),
        ("      1A", False, "Gagal: Kombinasi spasi dengan panjang kurang dari 8"),
        ("", False, "Gagal: Input kosong (Edge case ekstrim)"),
    ],
)
def test_password_rules(password, expected, deskripsi_sqa):
    result = is_password_valid(password)

    assert result == expected, f"Gagal pada skenario: {deskripsi_sqa}"

@pytest.mark.parametrize(
    "email, expected, deskripsi_sqa",
    [
        # --- POSITIVE TESTING ---
        ("mahasiswa@kampus.ac.id", True, "Lulus: Email valid dengan TLD ac.id"),
        ("user.name@domain.com", True, "Lulus: Email valid dengan titik dan TLD com"),
        # --- NEGATIVE TESTING ---
        ("usertanpadomain", False, "Gagal: Tidak ada domain dan @"),
        ("user@.com", False, "Gagal: Tidak ada nama domain sebelum titik"),
        ("@domain.com", False, "Gagal: Tidak ada username sebelum @"),
        ("user@domain", False, "Gagal: Tidak ada TLD"),
    ],
)
def test_email_rules(email, expected, deskripsi_sqa):
    result = is_email_valid(email)
    assert result == expected, f"Gagal pada skenario: {deskripsi_sqa}"

def test_password_hashing():
    plain_password = "SuperSecretPassword123!"
    
    # 1. Hasil hash tidak sama dengan password asli
    hashed = hash_password(plain_password)
    assert hashed != plain_password, "Hash password tidak boleh sama dengan plain text"
    
    # 2. Verifikasi mengembalikan True untuk password yang benar
    is_valid = verify_password(plain_password, hashed)
    assert is_valid is True, "Password yang benar harus berhasil diverifikasi"
    
    # 3. Verifikasi mengembalikan False untuk password yang salah
    is_invalid = verify_password("WrongPassword123!", hashed)
    assert is_invalid is False, "Password yang salah harus gagal diverifikasi"

@pytest.fixture
def db_setup():
    host = os.getenv("DB_HOST", "127.0.0.1")
    port = int(os.getenv("DB_PORT", 3306))
    user = os.getenv("DB_USER", "root")
    password = os.getenv("DB_PASSWORD", "root")
    db_name = os.getenv("DB_NAME", "test_db")
    
    connection = pymysql.connect(
        host=host,
        port=port,
        user=user,
        password=password,
        database=db_name,
        cursorclass=pymysql.cursors.DictCursor
    )
    with connection.cursor() as cursor:
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INT AUTO_INCREMENT PRIMARY KEY,
                email VARCHAR(255) UNIQUE NOT NULL,
                password VARCHAR(255) NOT NULL
            )
        ''')
        cursor.execute("TRUNCATE TABLE users")
    connection.commit()
    
    yield connection
    
    with connection.cursor() as cursor:
        cursor.execute("DROP TABLE users")
    connection.commit()
    connection.close()

def test_simpan_user_ke_db(db_setup):
    email = "test@domain.com"
    hashed_pw = hash_password("Password123!")
    
    result = simpan_user_ke_db(email, hashed_pw)
    assert result is True, "Penyimpanan ke DB seharusnya berhasil"
    
    with db_setup.cursor() as cursor:
        cursor.execute("SELECT email, password FROM users WHERE email = %s", (email,))
        row = cursor.fetchone()
        
    assert row is not None, "Data harus ada di database"
    assert row['email'] == email
    assert row['password'] == hashed_pw
