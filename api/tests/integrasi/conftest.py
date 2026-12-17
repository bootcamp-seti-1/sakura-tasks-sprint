from pathlib import Path

import pytest

from db import DB_CONFIG, get_connection

# api/tests/integrasi/conftest.py -> akar repo -> db/
FOLDER_DB = Path(__file__).resolve().parents[3] / "db"


def jalankan_sql(berkas):
    # baris komentar dibuang dulu: komentar di berkas migrasi memuat titik koma
    baris = berkas.read_text(encoding="utf-8").splitlines()
    teks = "\n".join(b for b in baris if not b.strip().startswith("--"))
    conn = get_connection()
    try:
        cur = conn.cursor()
        for perintah in teks.split(";"):
            if perintah.strip():
                cur.execute(perintah)
        conn.commit()
    finally:
        conn.close()


@pytest.fixture
def db_uji():
    """Mengembalikan database uji ke kondisi awal sebelum tiap tes."""
    nama = DB_CONFIG["database"]
    if not nama.endswith("_test"):
        pytest.exit(f"Menolak berjalan: database '{nama}' bukan database uji.", returncode=2)
    migrasi = sorted((FOLDER_DB / "migrations").glob("*.sql"))
    for berkas in [FOLDER_DB / "schema.sql", FOLDER_DB / "seed.sql", *migrasi]:
        jalankan_sql(berkas)
    yield
