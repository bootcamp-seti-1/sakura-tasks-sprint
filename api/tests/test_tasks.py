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


def test_daftar_task_filter_judul_dan_project_dengan_urut_tanggal(
    client, monkeypatch
):
    tangkap = {}

    def fetch_all_palsu(sql, params=()):
        tangkap["sql"] = sql
        tangkap["params"] = params
        return []

    monkeypatch.setattr("routers.tasks.fetch_all", fetch_all_palsu)

    respons = client.get(
        "/v1/tasks?q=desain&project_id=2&sort=due_date&order=desc"
    )

    assert respons.status_code == 200
    assert "LOWER(title) LIKE LOWER(%s)" in tangkap["sql"]
    assert "project_id = %s" in tangkap["sql"]
    assert "ORDER BY due_date IS NULL, due_date desc" in tangkap["sql"]
    assert tangkap["params"] == ("%desain%", 2, 10, 0)


def test_hapus_task_berhasil(client, monkeypatch):
    monkeypatch.setattr("routers.tasks.execute", lambda sql, params=(): 1)
    monkeypatch.setattr("routers.tasks.insert", lambda sql, params=(): 1)

    respons = client.delete("/v1/tasks/1")

    assert respons.status_code == 204
    assert respons.content == b""


def test_hapus_task_tidak_ada_menghasilkan_404(client, monkeypatch):
    monkeypatch.setattr("routers.tasks.execute", lambda sql, params=(): 0)
    monkeypatch.setattr("routers.tasks.insert", lambda sql, params=(): 1)

    respons = client.delete("/v1/tasks/99")

    assert respons.status_code == 404
    assert respons.json()["detail"] == "Task 99 tidak ditemukan"


def test_buat_task_project_tidak_ada_menghasilkan_400(client, monkeypatch):
    monkeypatch.setattr("routers.tasks.fetch_one", lambda sql, params=(): None)

    respons = client.post(
        "/v1/tasks",
        json={"project_id": 999, "title": "Tugas baru"},
    )

    assert respons.status_code == 400
    assert respons.json()["detail"] == "Project 999 tidak ada"


def test_buat_task_judul_terlalu_pendek_menghasilkan_422(client):
    respons = client.post(
        "/v1/tasks",
        json={"project_id": 1, "title": "ab"},
    )

    assert respons.status_code == 422
    assert any("title" in str(eror["loc"]) for eror in respons.json()["detail"])


def test_ubah_task_title_null_menghasilkan_422(client, monkeypatch, buat_baris):
    monkeypatch.setattr(
        "routers.tasks.fetch_one",
        lambda sql, params=(): buat_baris(),
    )

    respons = client.patch("/v1/tasks/1", json={"title": None})

    assert respons.status_code == 422
    assert "title" in respons.json()["detail"]


def test_hapus_task_mencatat_riwayat_hapus(client, monkeypatch):
    tangkap = {}

    monkeypatch.setattr("routers.tasks.execute", lambda sql, params=(): 1)

    def insert_palsu(sql, params=()):
        tangkap["sql"] = sql
        tangkap["params"] = params
        return 1

    monkeypatch.setattr("routers.tasks.insert", insert_palsu)

    respons = client.delete("/v1/tasks/1")

    assert respons.status_code == 204
    assert "INSERT INTO activities" in tangkap["sql"]
    assert tangkap["params"][0] == 1
    assert tangkap["params"][1] == "hapus"
