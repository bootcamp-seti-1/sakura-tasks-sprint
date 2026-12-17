from unittest.mock import Mock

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
    insert_spy = Mock(return_value=9)
    monkeypatch.setattr("routers.tasks.insert", insert_spy)

    respons = client.post("/v1/tasks", json={"project_id": 1, "title": "Uji arsitektur"})

    assert respons.status_code == 201
    assert respons.json()["id"] == 9
    assert insert_spy.call_count == 2

    sql_task, params_task = insert_spy.call_args_list[0].args
    sql_riwayat, params_riwayat = insert_spy.call_args_list[1].args

    assert "INSERT INTO tasks" in sql_task
    assert params_task == (1, "Uji arsitektur", "todo", 2, None)

    assert "INSERT INTO activities" in sql_riwayat
    assert params_riwayat == (9, "buat", "{}")


def test_hapus_task_berhasil(client, monkeypatch):
    monkeypatch.setattr("routers.tasks.execute", lambda sql, params=(): 1)
    monkeypatch.setattr("routers.tasks.insert", lambda sql, params=(): None)

    respons = client.delete("/v1/tasks/1")

    assert respons.status_code == 204
    assert respons.content == b""


def test_hapus_task_tidak_ditemukan(client, monkeypatch):
    monkeypatch.setattr("routers.tasks.execute", lambda sql, params=(): 0)

    respons = client.delete("/v1/tasks/99")

    assert respons.status_code == 404
    assert respons.json()["detail"] == "Task 99 tidak ditemukan"


def test_buat_task_dengan_project_tidak_ada(client, monkeypatch):
    monkeypatch.setattr("routers.tasks.fetch_one", lambda sql, params=(): None)

    respons = client.post(
        "/v1/tasks",
        json={"project_id": 999, "title": "Task baru"},
    )

    assert respons.status_code == 400
    assert respons.json()["detail"] == "Project 999 tidak ada"


def test_buat_task_dengan_judul_tidak_valid(client):
    respons = client.post(
        "/v1/tasks",
        json={"project_id": 1, "title": "ab"},
    )

    assert respons.status_code == 422
    assert "title" in respons.text


def test_patch_title_null_ditolak(client, monkeypatch, buat_baris):
    monkeypatch.setattr("routers.tasks.fetch_one", lambda sql, params=(): buat_baris())

    respons = client.patch("/v1/tasks/1", json={"title": None})

    assert respons.status_code == 422
    assert respons.json()["detail"] == "Field title tidak boleh null"


def test_hapus_task_mencatat_riwayat(client, monkeypatch):
    monkeypatch.setattr("routers.tasks.execute", lambda sql, params=(): 1)
    insert_spy = Mock()
    monkeypatch.setattr("routers.tasks.insert", insert_spy)

    respons = client.delete("/v1/tasks/1")

    assert respons.status_code == 204
    assert insert_spy.call_count == 1
    sql, params = insert_spy.call_args.args
    assert "INSERT INTO activities" in sql
    assert params == (1, "hapus", "{}")


def test_daftar_sampah_meminta_task_yang_dihapus(client, monkeypatch, buat_baris):
    tangkap = {}

    def fetch_all_palsu(sql, params=()):
        tangkap["sql"] = sql
        tangkap["params"] = params
        return [buat_baris(id=99)]

    monkeypatch.setattr("routers.tasks.fetch_all", fetch_all_palsu)

    respons = client.get("/v1/tasks/sampah?limit=5&offset=2")

    assert respons.status_code == 200
    assert [task["id"] for task in respons.json()] == [99]
    assert "deleted_at IS NOT NULL" in tangkap["sql"]
    assert tangkap["params"] == (5, 2)
