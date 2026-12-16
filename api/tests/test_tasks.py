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