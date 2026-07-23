import pytest

from main import is_password_valid, is_email_valid, hash_password, verify_password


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
