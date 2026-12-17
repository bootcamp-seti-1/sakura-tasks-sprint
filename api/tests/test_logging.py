import logging

import mysql.connector


def test_tugas_tidak_ada_dicatat_sebagai_warning(client, monkeypatch, caplog):
    monkeypatch.setattr("routers.tasks.fetch_one", lambda sql, params=(): None)

    with caplog.at_level(logging.WARNING, logger="sakura"):
        respons = client.get("/v1/tasks/99")

    assert respons.status_code == 404
    assert "tugas tidak ditemukan id=99" in caplog.text


def test_permintaan_dicatat_dan_memberi_header_id(client, monkeypatch, buat_baris, caplog):
    monkeypatch.setattr(
        "routers.tasks.fetch_one",
        lambda sql, params=(): buat_baris(),
    )

    with caplog.at_level(logging.INFO, logger="sakura.http"):
        respons = client.get("/v1/tasks/1")

    assert "GET /v1/tasks/1 -> 200" in caplog.text
    assert len(respons.headers["X-Request-ID"]) == 8
    log_permintaan = next(
        record for record in caplog.records if record.name == "sakura.http"
    )
    assert log_permintaan.request_id == respons.headers["X-Request-ID"]


def test_gagal_database_dilog_dengan_traceback_dan_pesan_umum(
    client, monkeypatch, caplog
):
    def database_mati(sql, params=()):
        raise mysql.connector.Error("database offline")

    monkeypatch.setattr("routers.tasks.fetch_all", database_mati)

    with caplog.at_level(logging.ERROR, logger="sakura"):
        respons = client.get("/v1/tasks")

    assert respons.status_code == 500
    assert respons.json() == {
        "detail": "Terjadi masalah di database. Coba lagi nanti."
    }
    db_record = next(record for record in caplog.records if record.name == "sakura.db")
    assert db_record.exc_info is not None
    assert "database offline" in caplog.text
