from datetime import date, timedelta

import pytest

pytestmark = pytest.mark.integration


def test_filter_priority_1_memberi_tiga_tugas(client, db_uji):
    respons = client.get("/v1/tasks?priority=1")

    assert [t["id"] for t in respons.json()] == [1, 2, 4]


def test_alur_buat_ubah_hapus(client, db_uji):
    besok = (date.today() + timedelta(days=1)).isoformat()

    buat = client.post("/v1/tasks", json={"project_id": 1, "title": "Uji alur", "due_date": besok})
    assert buat.status_code == 201, buat.text
    id_baru = buat.json()["id"]

    ke_doing = client.patch(f"/v1/tasks/{id_baru}", json={"status": "doing"})
    assert ke_doing.status_code == 200, ke_doing.text
    assert ke_doing.json()["status"] == "doing"

    ubah = client.patch(f"/v1/tasks/{id_baru}", json={"status": "done"})
    assert ubah.status_code == 200, ubah.text
    data_ubah = ubah.json()
    assert data_ubah.get("status") == "done", data_ubah

    assert client.delete(f"/v1/tasks/{id_baru}").status_code == 204
    assert client.get(f"/v1/tasks/{id_baru}").status_code == 404