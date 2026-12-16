from datetime import date, timedelta

import pytest
from pydantic import ValidationError

from schemas import CommentCreate, LabelCreate, TaskCreate, TaskUpdate, cek_tanggal


def data_valid(**ganti):
    """Data minimal yang valid; tiap tes hanya mengganti bagian yang diuji."""
    data = {"project_id": 1, "title": "Cetak struk"}
    data.update(ganti)
    return data


# --- Bagian B ---

def test_tanggal_hari_ini_diterima():
    hari_ini = date.today()

    hasil = cek_tanggal(hari_ini)

    assert hasil == hari_ini


# --- Bagian C1 ---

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


# --- Bagian C2: Tantangan ---

@pytest.mark.parametrize("priority", [0, 4])
def test_priority_di_luar_batas_ditolak(priority):
    with pytest.raises(ValidationError) as info:
        TaskCreate(**data_valid(priority=priority))

    assert info.value.errors()[0]["loc"] == ("priority",)


def test_status_tidak_valid_ditolak():
    with pytest.raises(ValidationError) as info:
        TaskCreate(**data_valid(status="selesai"))

    assert info.value.errors()[0]["loc"] == ("status",)


def test_field_tak_dikenal_ditolak():
    with pytest.raises(ValidationError) as info:
        TaskCreate(**data_valid(warna="merah"))

    assert info.value.errors()[0]["loc"] == ("warna",)


def test_due_date_kemarin_ditolak():
    kemarin = date.today() - timedelta(days=1)

    with pytest.raises(ValidationError) as info:
        TaskCreate(**data_valid(due_date=kemarin))

    assert "sudah lewat" in str(info.value)


def test_task_update_kosong_menghasilkan_dict_kosong():
    update = TaskUpdate()

    assert update.model_dump(exclude_unset=True) == {}


def test_task_update_hanya_memuat_field_yang_diubah():
    update = TaskUpdate(status="done")

    assert update.model_dump(exclude_unset=True) == {"status": "done"}


def test_label_create_warna_merah_ditolak():
    with pytest.raises(ValidationError) as info:
        LabelCreate(name="Urgent", color="merah")

    assert info.value.errors()[0]["loc"] == ("color",)


def test_comment_create_isi_hanya_spasi_ditolak():
    with pytest.raises(ValidationError) as info:
        CommentCreate(author="Budi", body="   ")

    assert info.value.errors()[0]["loc"] == ("body",)