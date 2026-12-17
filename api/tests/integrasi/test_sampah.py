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


def test_statistik_mempertahankan_proyek_tanpa_task_aktif(client, db_uji):
    assert client.delete("/v1/tasks/6").status_code == 204
    assert client.delete("/v1/tasks/7").status_code == 204

    respons = client.get("/v1/statistik")

    proyek = next((p for p in respons.json()["projects"] if p["id"] == 3), None)
    assert proyek is not None
    assert proyek["total"] == 0
    assert proyek["persen"] == 0


def test_tugas_terhapus_tidak_masuk_daftar_terlambat(client, db_uji):
    assert client.delete("/v1/tasks/6").status_code == 204

    respons = client.get("/v1/statistik")

    assert respons.status_code == 200
    assert 6 not in [task["id"] for task in respons.json()["terlambat"]]


def test_daftar_task_proyek_tidak_memuat_task_terhapus(client, db_uji):
    assert client.delete("/v1/tasks/3").status_code == 204

    respons = client.get("/v1/projects/1/tasks")

    assert respons.status_code == 200
    assert 3 not in [task["id"] for task in respons.json()]


def test_task_terhapus_tidak_dihitung_batas_status_doing(client, db_uji):
    dibuat = []
    for nomor in range(3):
        respons = client.post(
            "/v1/tasks",
            json={
                "project_id": 2,
                "title": f"Doing {nomor}",
                "status": "doing",
            },
        )
        assert respons.status_code == 201, respons.json()
        dibuat.append(respons.json()["id"])

    assert client.delete(f"/v1/tasks/{dibuat[0]}").status_code == 204

    respons = client.patch("/v1/tasks/5", json={"status": "doing"})

    assert respons.status_code == 200, respons.json()
    assert respons.json()["status"] == "doing"