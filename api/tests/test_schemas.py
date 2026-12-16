from datetime import date, timedelta

import pytest
from pydantic import ValidationError

from schemas import TaskCreate, TaskUpdate, cek_tanggal


def test_tanggal_hari_ini_diterima():
    hari_ini = date.today()                  # Arrange: siapkan

    hasil = cek_tanggal(hari_ini)            # Act: jalankan

    assert hasil == hari_ini                 # Assert: periksa

def data_valid(**ganti):
    """Data minimal yang valid; tiap tes hanya mengganti bagian yang diuji."""
    data = {"project_id": 1, "title": "Cetak struk"}
    data.update(ganti)
    return data


def test_title_dibersihkan_dari_spasi_pinggir():
    task = TaskCreate(**data_valid(title="  Cetak struk  "))

    assert task.title == "Cetak struk"


@pytest.mark.parametrize("title", ["", "ab", "  ab  ", "a" * 151])
def test_title_tidak_valid_ditolak(title):
    with pytest.raises(ValidationError) as info:
        TaskCreate(**data_valid(title=title))

    assert info.value.errors()[0]["loc"] == ("title",)


@pytest.mark.parametrize("title", ["abc", "a" * 150])
def test_title_di_batas_diterima(title):
    assert TaskCreate(**data_valid(title=title)).title == title

    