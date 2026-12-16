import logging


def test_tugas_tidak_ada_dicatat_sebagai_warning(client, monkeypatch, caplog):
    monkeypatch.setattr("routers.tasks.fetch_one", lambda sql, params=(): None)

    with caplog.at_level(logging.WARNING, logger="sakura"):
        respons = client.get("/v1/tasks/99")

    assert respons.status_code == 404
    assert "tugas tidak ditemukan id=99" in caplog.text


def test_permintaan_dicatat_dan_memberi_header_id(client, monkeypatch, buat_baris, caplog):
    monkeypatch.setattr("routers.tasks.fetch_one", lambda sql, params=(): buat_baris())

    with caplog.at_level(logging.INFO, logger="sakura.http"):
        respons = client.get("/v1/tasks/1")

    assert "GET /v1/tasks/1 -> 200" in caplog.text
    assert len(respons.headers["X-Request-ID"]) == 8