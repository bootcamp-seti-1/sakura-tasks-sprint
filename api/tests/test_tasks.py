import csv
import io
from datetime import date, datetime


def test_detail_task_ditemukan(client, monkeypatch, buat_baris):
    monkeypatch.setattr("routers.tasks.fetch_one", lambda sql, params=(): buat_baris())

    respons = client.get("/v1/tasks/1")

    assert respons.status_code == 200
    assert respons.json()["title"] == "Desain halaman utama"


def test_detail_task_tidak_ada_menghasilkan_404(client, monkeypatch):
    monkeypatch.setattr("routers.tasks.fetch_one", lambda sql, params=(): None)

    respons = client.get("/v1/tasks/99")

    assert respons.status_code == 404
    assert respons.json()["detail"] == "Task 99 tidak ditemukan"

def test_buat_task_berhasil(client, monkeypatch, buat_baris):
    jawaban = iter([{"id": 1}, buat_baris(id=9, title="Uji arsitektur")])
    monkeypatch.setattr("routers.tasks.fetch_one", lambda sql, params=(): next(jawaban))
    monkeypatch.setattr("routers.tasks.insert", lambda sql, params=(): 9)

    respons = client.post("/v1/tasks", json={"project_id": 1, "title": "Uji arsitektur"})

    assert respons.status_code == 201
    assert respons.json()["id"] == 9

def test_daftar_task_menyusun_filter(client, monkeypatch):
    tangkap = {}

    def fetch_all_palsu(sql, params=()):
        tangkap["sql"] = sql
        tangkap["params"] = params
        return []

    monkeypatch.setattr("routers.tasks.fetch_all", fetch_all_palsu)

    respons = client.get("/v1/tasks?status=done&priority=1")

    assert respons.status_code == 200
    assert "status = %s AND priority = %s" in tangkap["sql"]
    assert tangkap["params"] == ("done", 1, 10, 0)


def test_ekspor_task_csv(client, monkeypatch, buat_baris):
    task = buat_baris(
        title="Desain, halaman utama",
        due_date=date(2026, 11, 20),
        created_at=datetime(2026, 11, 1, 9, 0, 0),
    )
    monkeypatch.setattr("routers.tasks.fetch_all", lambda sql: [task])

    respons = client.get("/v1/tasks/ekspor.csv")

    baris = list(csv.reader(io.StringIO(respons.text)))
    assert respons.status_code == 200
    assert respons.headers["content-type"].startswith("text/csv")
    assert respons.headers["content-disposition"] == "attachment; filename=tugas.csv"
    assert baris == [
        ["id", "project_id", "title", "status", "priority", "due_date", "created_at"],
        ["1", "1", "Desain, halaman utama", "done", "1", "2026-11-20", "2026-11-01T09:00:00"],
    ]


def test_ekspor_task_csv_tidak_menyertakan_task_terhapus(client, monkeypatch, buat_baris):
    task_aktif = buat_baris(id=1, title="Task aktif")
    kueri = {}

    def fetch_all_palsu(sql):
        kueri["sql"] = sql
        return [task_aktif]

    monkeypatch.setattr("routers.tasks.fetch_all", fetch_all_palsu)

    respons = client.get("/v1/tasks/ekspor.csv")

    baris = list(csv.reader(io.StringIO(respons.text)))
    assert "`deleted_at` IS NULL" in kueri["sql"]
    assert [baris[1][0], baris[1][2]] == ["1", "Task aktif"]

# --- Bagian D5: Tantangan ---

def test_hapus_task_berhasil_204(client, monkeypatch):
    riwayat = []
    monkeypatch.setattr("routers.tasks.execute", lambda sql, params=(): 1)
    monkeypatch.setattr(
        "routers.tasks.insert", lambda sql, params=(): riwayat.append((sql, params)) or 1
    )

    respons = client.delete("/v1/tasks/1")

    assert respons.status_code == 204
    assert respons.content == b""
    assert len(riwayat) == 1


def test_hapus_task_tidak_ada_404(client, monkeypatch):
    monkeypatch.setattr("routers.tasks.execute", lambda sql, params=(): 0)

    respons = client.delete("/v1/tasks/99")

    assert respons.status_code == 404


def test_buat_task_project_tidak_ada_400(client, monkeypatch):
    monkeypatch.setattr("routers.tasks.fetch_one", lambda sql, params=(): None)

    respons = client.post("/v1/tasks", json={"project_id": 999, "title": "Judul valid"})

    assert respons.status_code == 400


def test_buat_task_judul_pendek_422(client):
    respons = client.post("/v1/tasks", json={"project_id": 1, "title": "ab"})

    assert respons.status_code == 422


def test_patch_task_title_null_422(client, monkeypatch, buat_baris):
    monkeypatch.setattr("routers.tasks.fetch_one", lambda sql, params=(): buat_baris())

    respons = client.patch("/v1/tasks/1", json={"title": None})

    assert respons.status_code == 422


def test_hapus_task_mencatat_riwayat_hapus(client, monkeypatch):
    tangkap = {}

    def insert_palsu(sql, params=()):
        tangkap["sql"] = sql
        tangkap["params"] = params
        return 1

    monkeypatch.setattr("routers.tasks.execute", lambda sql, params=(): 1)
    monkeypatch.setattr("routers.tasks.insert", insert_palsu)

    respons = client.delete("/v1/tasks/1")

    assert respons.status_code == 204
    assert tangkap["params"] == (1, "hapus", "{}")

def test_daftar_task_dengan_filter_status_dan_priority(client, monkeypatch, buat_baris):
    baris_cocok = [buat_baris(id=2, status="done", priority=1)]
    monkeypatch.setattr("routers.tasks.fetch_all", lambda sql, params=(): baris_cocok)

    respons = client.get("/v1/tasks?status=done&priority=1")

    assert respons.status_code == 200
    assert len(respons.json()) == 1
    assert respons.json()[0]["id"] == 2

def test_ekspor_tugas_csv_mengembalikan_csv(client, monkeypatch, buat_baris):
    baris = [buat_baris(id=1, title="Tugas ekspor")]
    monkeypatch.setattr("routers.tasks.fetch_all", lambda sql, params=(): baris)

    respons = client.get("/v1/tasks/ekspor.csv")

    assert respons.status_code == 200
    assert respons.headers["content-type"].startswith("text/csv")
    assert "Tugas ekspor" in respons.text

def test_pulihkan_task_tidak_ada_di_sampah_mengembalikan_404(client, monkeypatch):
    monkeypatch.setattr("routers.tasks.fetch_one", lambda sql, params=(): None)

    respons = client.post("/v1/tasks/99/pulihkan")

    assert respons.status_code == 404