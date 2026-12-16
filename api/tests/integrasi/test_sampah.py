import pytest

pytestmark = pytest.mark.integration


def test_tugas_di_sampah_tidak_dihitung_statistik(client, db_uji):
    client.delete("/v1/tasks/5")

    respons = client.get("/v1/statistik")

    assert respons.json()["status"]["todo"] == 4


def test_tugas_di_sampah_tidak_dihitung_ringkasan_proyek(client, db_uji):
    client.delete("/v1/tasks/3")

    respons = client.get("/v1/projects/1/ringkasan")

    assert respons.json()["todo"] == 0


def test_tugas_di_sampah_tidak_muncul_di_ekspor_csv(client, db_uji):
    client.delete("/v1/tasks/5")

    respons = client.get("/v1/tasks/ekspor.csv")

    assert respons.status_code == 200
    assert "Cetak struk" not in respons.text