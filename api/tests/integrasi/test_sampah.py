import pytest

pytestmark = pytest.mark.integration


def test_tugas_di_sampah_tidak_dihitung_statistik(client, db_uji):
    client.delete("/v1/tasks/5")

    respons = client.get("/v1/statistik")

    assert respons.json()["status"]["todo"] == 4


def test_proyek_tetap_muncul_jika_semua_tugasnya_di_sampah(client, db_uji):
    for task_id in (4, 5, 8):
        assert client.delete(f"/v1/tasks/{task_id}").status_code == 204

    respons = client.get("/v1/statistik")
    project = next(item for item in respons.json()["projects"] if item["id"] == 2)

    assert project["total"] == 0
    assert project["selesai"] == 0
    assert project["persen"] == 0


def test_tugas_di_sampah_tidak_masuk_daftar_terlambat(client, db_uji):
    assert client.delete("/v1/tasks/6").status_code == 204

    respons = client.get("/v1/statistik")

    assert 6 not in [task["id"] for task in respons.json()["terlambat"]]


def test_tugas_proyek_dan_ringkasan_mengecualikan_tugas_di_sampah(client, db_uji):
    assert client.delete("/v1/tasks/5").status_code == 204

    tasks = client.get("/v1/projects/2/tasks")
    ringkasan = client.get("/v1/projects/2/ringkasan")

    assert 5 not in [task["id"] for task in tasks.json()]
    assert ringkasan.json()["todo"] == 2


def test_ekspor_csv_tidak_memuat_tugas_di_sampah(client, db_uji):
    assert client.delete("/v1/tasks/5").status_code == 204

    respons = client.get("/v1/tasks/ekspor.csv")

    assert respons.status_code == 200
    assert "Cetak struk" not in respons.text


def test_tugas_di_sampah_tidak_dihitung_batas_status_doing(client, db_uji):
    dibuat_aktif = client.post(
        "/v1/tasks",
        json={"project_id": 1, "title": "Doing aktif", "status": "doing"},
    )
    dibuat_sampah = client.post(
        "/v1/tasks",
        json={"project_id": 1, "title": "Doing di sampah", "status": "doing"},
    )
    assert dibuat_aktif.status_code == 201
    assert dibuat_sampah.status_code == 201
    assert client.delete(f"/v1/tasks/{dibuat_sampah.json()['id']}").status_code == 204

    respons = client.patch("/v1/tasks/3", json={"status": "doing"})

    assert respons.status_code == 200
    assert respons.json()["status"] == "doing"
