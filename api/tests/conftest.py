import os
from datetime import date, datetime

# Harus dijalankan SEBELUM `db` diimpor, karena db.py membaca variabel ini.
# Tes dengan database palsu tidak pernah membuka koneksi sungguhan.
os.environ.setdefault("DB_USER", "tidak-dipakai")
os.environ.setdefault("DB_PASSWORD", "tidak-dipakai")

import pytest


@pytest.fixture
def client():
    from fastapi.testclient import TestClient

    from main import app

    return TestClient(app)


@pytest.fixture
def buat_baris():
    """Pabrik baris tugas palsu, bentuknya sama dengan hasil SELECT."""

    def _buat(**ganti):
        data = {
            "id": 1,
            "project_id": 1,
            "title": "Desain halaman utama",
            "status": "done",
            "priority": 1,
            "due_date": date(2026, 11, 20),
            "created_at": datetime(2026, 11, 1, 9, 0, 0),
        }
        data.update(ganti)
        return data

    return _buat
