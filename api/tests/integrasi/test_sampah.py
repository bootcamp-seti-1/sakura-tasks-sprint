import pytest

pytestmark = pytest.mark.integration


def test_tugas_di_sampah_tidak_dihitung_statistik(client, db_uji):
    client.delete("/v1/tasks/5")

    respons = client.get("/v1/statistik")

    assert respons.json()["status"]["todo"] == 4
