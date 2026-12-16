from datetime import date, timedelta

import pytest

pytestmark = pytest.mark.integration


def test_filter_priority_1_memberi_tiga_tugas(client, db_uji):
    respons = client.get("/v1/tasks?priority=1")

    assert [t["id"] for t in respons.json()] == [1, 2, 4]


def test_alur_buat_ubah_hapus(client, db_uji):
    besok = (date.today() + timedelta(days=1)).isoformat()

    buat = client.post("/v1/tasks", json={"project_id": 1, "title": "Uji alur", "due_date": besok})
    assert buat.status_code == 201
    id_baru = buat.json()["id"]

    mulai = client.patch(f"/v1/tasks/{id_baru}", json={"status": "doing"})
    assert mulai.status_code == 200
    assert mulai.json()["status"] == "doing"

    ubah = client.patch(f"/v1/tasks/{id_baru}", json={"status": "done"})
    assert ubah.status_code == 200
    assert ubah.json()["status"] == "done"

    hapus = client.delete(f"/v1/tasks/{id_baru}")
    assert hapus.status_code == 204
    assert hapus.content == b""
    assert client.get(f"/v1/tasks/{id_baru}").status_code == 404
