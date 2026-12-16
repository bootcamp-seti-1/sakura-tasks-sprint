import pytest

pytestmark = pytest.mark.integration


def test_tugas_di_sampah_tidak_dihitung_statistik(client, db_uji):
    client.delete("/v1/tasks/5")

    respons = client.get("/v1/statistik")

    assert respons.json()["status"]["todo"] == 4


def test_ringkasan_project_tidak_menghitung_tugas_di_sampah(client, db_uji):
    client.delete("/v1/tasks/3")

    respons = client.get("/v1/projects/1/ringkasan")

    assert respons.status_code == 200
    assert respons.json()["todo"] == 0


def test_ekspor_csv_tidak_memuat_tugas_di_sampah(client, db_uji):
    client.delete("/v1/tasks/5")

    respons = client.get("/v1/tasks/ekspor.csv")

    assert respons.status_code == 200
    assert "Cetak struk" not in respons.text

def test_progres_project_tetap_muncul_meski_semua_task_dihapus(client, db_uji):
    # Project 1 punya task 1, 2, 3 di seed.sql
    client.delete("/v1/tasks/1")
    client.delete("/v1/tasks/2")
    client.delete("/v1/tasks/3")

    respons = client.get("/v1/statistik")
    proyek_1 = next(p for p in respons.json()["projects"] if p["id"] == 1)

    assert proyek_1["total"] == 0
    assert proyek_1["selesai"] == 0
    assert proyek_1["persen"] == 0


def test_tugas_terlambat_di_sampah_tidak_dihitung(client, db_uji):
    # Task 1 (due_date 2026-11-20) diubah ke todo lalu dihapus
    client.patch("/v1/tasks/1", json={"status": "doing"})
    client.patch("/v1/tasks/1", json={"status": "todo"})
    client.delete("/v1/tasks/1")

    respons = client.get("/v1/statistik")
    ids_terlambat = [t["id"] for t in respons.json()["terlambat"]]

    assert 1 not in ids_terlambat


def test_daftar_task_project_tidak_memuat_tugas_di_sampah(client, db_uji):
    client.delete("/v1/tasks/3")

    respons = client.get("/v1/projects/1/tasks")
    ids = [t["id"] for t in respons.json()]

    assert respons.status_code == 200
    assert ids == [1, 2]