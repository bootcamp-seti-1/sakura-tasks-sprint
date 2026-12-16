# E5 — Tangkap bug dari klien
# Keluhannya: tugas yang dihapus masih dihitung. Menurut aturan sprint (tugas/kamis/3-tempat-sampah-P09-P04.md), tugas di sampah harus hilang di semua tempat. Buktikan dengan tes.

# File: tests/integrasi/test_sampah.py (baru)

import pytest

pytestmark = pytest.mark.integration


def test_tugas_di_sampah_tidak_dihitung_statistik(client, db_uji):
    client.delete("/v1/tasks/5")

    respons = client.get("/v1/statistik")

    assert respons.json()["status"]["todo"] == 4

def test_tugas_di_sampah_tidak_dihitung_ringkasan_project(client, db_uji):
    client.delete("/v1/tasks/3")

    respons = client.get("/v1/projects/1/ringkasan")

    assert respons.json()["todo"] == 0


def test_tugas_di_sampah_tidak_masuk_ekspor_csv(client, db_uji):
    client.delete("/v1/tasks/5")

    respons = client.get("/v1/tasks/ekspor.csv")

    assert "Cetak struk" not in respons.text