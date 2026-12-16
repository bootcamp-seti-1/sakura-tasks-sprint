import csv
import io
import json
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, File, HTTPException, Path, Query, Response, UploadFile
from pydantic import ValidationError

from db import execute, fetch_all, fetch_one, insert, transaksi
from schemas import Activity, Label, Status, Task, TaskCreate, TaskLabelsUpdate, TaskUpdate

router = APIRouter(prefix="/v1/tasks", tags=["tasks"])

KOLOM = "id, project_id, title, status, priority, due_date, created_at"
TaskId = Annotated[int, Path(ge=1, description="ID task")]

TRANSISI_STATUS = {
    "todo": {"doing"},
    "doing": {"done", "todo"},
    "done": {"doing"},
}

def ambil_task(task_id: int) -> dict:
    """Task aktif (belum dihapus). Untuk semua endpoint normal."""
    task = fetch_one(
        f"SELECT {KOLOM} FROM tasks WHERE id = %s AND deleted_at IS NULL",
        (task_id,),
    )
    if task is None:
        raise HTTPException(404, f"Task {task_id} tidak ditemukan")
    return task

cari_task = ambil_task

def ambil_task_sampah(task_id: int) -> dict:
    """Task YANG SUDAH DIHAPUS. Hanya untuk endpoint pulihkan."""
    task = fetch_one(
        f"SELECT {KOLOM}, deleted_at FROM tasks WHERE id = %s AND deleted_at IS NOT NULL",
        (task_id,),
    )
    if task is None:
        raise HTTPException(404, f"Task {task_id} tidak ada di sampah")
    return task

TaskDep = Annotated[dict, Depends(ambil_task)]
TaskSampahDep = Annotated[dict, Depends(ambil_task_sampah)]

def pastikan_project_ada(project_id: int) -> None:
    if fetch_one("SELECT id FROM projects WHERE id = %s", (project_id,)) is None:
        raise HTTPException(400, f"Project {project_id} tidak ada")

def _label_task(task_id: int) -> list[dict]:
    return fetch_all(
        "SELECT l.id, l.name, l.color "
        "FROM labels l "
        "JOIN task_labels tl ON tl.label_id = l.id "
        "WHERE tl.task_id = %s "
        "ORDER BY l.id",
        (task_id,),
    )

def catat(task_id: int, action: str, changes: dict) -> None:
    insert(
        "INSERT INTO activities (task_id, action, changes) VALUES (%s, %s, %s)",
        (task_id, action, json.dumps(changes, default=str)),
    )

@router.get("/sampah", response_model=list[Task])
def daftar_sampah(
    limit: Annotated[int, Query(ge=1, le=100)] = 10,
    offset: Annotated[int, Query(ge=0)] = 0,
):
    return fetch_all(
        f"SELECT {KOLOM} FROM tasks "
        "WHERE deleted_at IS NOT NULL "
        "ORDER BY deleted_at DESC LIMIT %s OFFSET %s",
        (limit, offset),
    )

@router.get("/ekspor.csv")
def ekspor_tugas_csv():
    tasks = fetch_all(f"SELECT {KOLOM} FROM tasks WHERE `deleted_at` IS NULL ORDER BY id")

    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(["id", "project_id", "title", "status", "priority", "due_date", "created_at"])

    for task in tasks:
        due_date = task.get("due_date")
        created_at = task.get("created_at")
        writer.writerow([
            task.get("id"),
            task.get("project_id"),
            task.get("title"),
            task.get("status"),
            task.get("priority"),
            due_date.isoformat() if hasattr(due_date, "isoformat") else (due_date or ""),
            created_at.isoformat() if hasattr(created_at, "isoformat") else (created_at or ""),
        ])

    return Response(
        content=buffer.getvalue(),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=tugas.csv"},
    )


@router.post("/impor")
async def impor_tugas_csv(file: UploadFile = File(...)):
    raw_bytes = await file.read()
    text = raw_bytes.decode("utf-8-sig")
    reader = csv.DictReader(io.StringIO(text))

    kesalahan: list[dict] = []
    data_valid: list[TaskCreate] = []

    # Baris 1 adalah header, sehingga baris data pertama adalah baris 2.
    for nomor_baris, row in enumerate(reader, start=2):
        cleaned_row = {
            (k.strip() if isinstance(k, str) else k): (v.strip() if isinstance(v, str) else v)
            for k, v in row.items()
            if k is not None
        }

        if cleaned_row.get("due_date") == "":
            cleaned_row["due_date"] = None

        try:
            payload = TaskCreate(**cleaned_row)
        except ValidationError as exc:
            for err in exc.errors():
                loc = [str(part) for part in err.get("loc", [])]
                field = ".".join(loc)
                err_type = err.get("type", "")
                msg = err.get("msg", "data tidak valid")

                if field == "title" and ("too_short" in err_type or "min_length" in err_type or "at least" in msg):
                    pesan = "title terlalu pendek"
                else:
                    pesan = f"{field}: {msg}" if field else msg

                kesalahan.append({"baris": nomor_baris, "pesan": pesan})
            continue

        if fetch_one("SELECT id FROM projects WHERE id = %s AND `deleted_at` IS NULL", (payload.project_id,)) is None:
            kesalahan.append({
                "baris": nomor_baris,
                "pesan": f"Project {payload.project_id} tidak ada",
            })
            continue

        data_valid.append(payload)

    if kesalahan:
        raise HTTPException(status_code=422, detail={"kesalahan": kesalahan})

    sql = (
        "INSERT INTO tasks (project_id, title, status, priority, due_date) "
        "VALUES (%s, %s, %s, %s, %s)"
    )
    rows_params = [
        (item.project_id, item.title, item.status, item.priority, item.due_date)
        for item in data_valid
    ]

    with transaksi() as cur:
        cur.executemany(sql, rows_params)

    return {"diimpor": len(data_valid)}


def validasi_perubahan_status(task_lama: dict, status_baru: str, project_id_baru: int) -> None:
    status_lama = task_lama["status"]

    if status_baru != status_lama:
        if status_baru not in TRANSISI_STATUS.get(status_lama, set()):
            raise HTTPException(
                status_code=409,
                detail=f"Tugas {status_lama} tidak boleh langsung diubah ke {status_baru}",
            )

    if status_baru == "doing":
        hasil = fetch_one(
            "SELECT COUNT(*) AS jumlah FROM tasks "
            "WHERE project_id = %s AND status = 'doing' AND id != %s",
            (project_id_baru, task_lama["id"]),
        )
        if hasil and hasil["jumlah"] >= 3:
            raise HTTPException(
                status_code=409,
                detail="Satu proyek maksimal memiliki 3 tugas berstatus doing",
            )


@router.get("", response_model=list[Task])
def daftar_task(
    status: Status | None = None,
    priority: Annotated[int | None, Query(ge=1, le=3)] = None,
    q: str | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 10,
    project_id: int | None = Query(default=None, ge=1),
    sort: Literal["id", "due_date", "priority"] = "id",
    order: Literal["asc", "desc"] = "asc",
    offset: Annotated[int, Query(ge=0)] = 0,
):
    syarat = ["deleted_at IS NULL"]
    params = []
    if status is not None:
        syarat.append("status = %s")
        params.append(status)
    if priority is not None:
        syarat.append("priority = %s")
        params.append(priority)
    if q is not None and q.strip() != "":
        syarat.append("LOWER(title) LIKE LOWER(%s)")
        params.append(f"%{q.strip()}%")
    if project_id is not None:
        syarat.append("project_id = %s")
        params.append(project_id)

    where = f"WHERE {' AND '.join(syarat)}" if syarat else ""
    if sort == "due_date":
        urutan = f"ORDER BY due_date IS NULL, due_date {order}"
    else:
        urutan = f"ORDER BY {sort} {order}"
    sql = f"SELECT {KOLOM} FROM tasks {where} {urutan} LIMIT %s OFFSET %s"
    params += [limit, offset]
    return fetch_all(sql, tuple(params))

@router.get("/{task_id:int}", response_model=Task)
def detail_task(task: TaskDep):
    return task

@router.get("/{task_id}/activities", response_model=list[Activity])
def daftar_aktivitas(task_id: int):
    activities = fetch_all(
        "SELECT id, action, changes, created_at FROM activities "
        "WHERE task_id = %s ORDER BY id DESC",
        (task_id,),
    )
    for activity in activities:
        activity["changes"] = json.loads(activity["changes"])
    return activities

@router.post("", response_model=Task, status_code=201)
def buat_task(body: TaskCreate):
    pastikan_project_ada(body.project_id)
    id_baru = insert(
        "INSERT INTO tasks (project_id, title, status, priority, due_date) "
        "VALUES (%s, %s, %s, %s, %s)",
        (body.project_id, body.title, body.status, body.priority, body.due_date),
    )
    catat(id_baru, "buat", {})
    return ambil_task(id_baru)

@router.put("/{task_id:int}", response_model=Task)
def ganti_task(body: TaskCreate, task: TaskDep):
    pastikan_project_ada(body.project_id)
    validasi_perubahan_status(task, body.status, body.project_id)

    nilai_baru = body.model_dump()
    changes = {
        kolom: [task[kolom], nilai]
        for kolom, nilai in nilai_baru.items()
        if task[kolom] != nilai
    }

    jumlah = execute(
        "UPDATE tasks SET project_id = %s, title = %s, status = %s, "
        "priority = %s, due_date = %s WHERE id = %s",
        (body.project_id, body.title, body.status, body.priority, body.due_date, task["id"]),
    )
    if jumlah and changes:
        catat(task["id"], "ubah", changes)
    return ambil_task(task["id"])

@router.patch("/{task_id:int}", response_model=Task)
def ubah_sebagian_task(body: TaskUpdate, task: TaskDep):
    task_lama = task
    perubahan = body.model_dump(exclude_unset=True)

    tidak_boleh_null = [k for k, v in perubahan.items() if v is None and k != "due_date"]
    if tidak_boleh_null:
        raise HTTPException(422, f"Field {', '.join(tidak_boleh_null)} tidak boleh null")
    if "project_id" in perubahan:
        pastikan_project_ada(perubahan["project_id"])

    status_tujuan = perubahan.get("status", task_lama["status"])
    project_tujuan = perubahan.get("project_id", task_lama["project_id"])
    validasi_perubahan_status(task_lama, status_tujuan, project_tujuan)

    if perubahan:
        changes = {
            kolom: [task[kolom], nilai]
            for kolom, nilai in perubahan.items()
            if task[kolom] != nilai
        }
        set_sql = ", ".join(f"{kolom} = %s" for kolom in perubahan)
        jumlah = execute(
            f"UPDATE tasks SET {set_sql} WHERE id = %s",
            (*perubahan.values(), task["id"]),
        )
        if jumlah and changes:
            catat(task["id"], "ubah", changes)
    return ambil_task(task["id"])

@router.delete("/{task_id:int}", status_code=204)
def hapus_task(task_id: int):
    """Pindahkan task ke sampah (soft delete), bukan hapus permanen."""
    jumlah = execute(
        "UPDATE tasks SET deleted_at = NOW() WHERE id = %s AND deleted_at IS NULL",
        (task_id,),
    )
    if jumlah == 0:
        raise HTTPException(404, f"Task {task_id} tidak ditemukan")
    catat(task_id, "hapus", {})

@router.post("/{task_id:int}/pulihkan", response_model=Task)
def pulihkan_task(task: TaskSampahDep):
    execute("UPDATE tasks SET deleted_at = NULL WHERE id = %s", (task["id"],))
    return ambil_task(task["id"])

@router.get("/{task_id:int}/labels", response_model=list[Label])
def label_milik_task(task: TaskDep):
    return _label_task(task["id"])

@router.put("/{task_id:int}/labels", response_model=list[Label])
def ganti_label_task(body: TaskLabelsUpdate, task: TaskDep):
    label_ids = list(dict.fromkeys(body.label_ids))

    if label_ids:
        placeholders = ", ".join(["%s"] * len(label_ids))
        rows = fetch_all(
            f"SELECT id FROM labels WHERE id IN ({placeholders})",
            tuple(label_ids),
        )
        ada_ids = {r["id"] for r in rows}
        hilang = [lid for lid in label_ids if lid not in ada_ids]
        if hilang:
            raise HTTPException(400, f"Label ids tidak ditemukan: {hilang}")

    with transaksi() as cur:
        cur.execute("DELETE FROM task_labels WHERE task_id = %s", (task["id"],))
        if label_ids:
            cur.executemany(
                "INSERT INTO task_labels (task_id, label_id) VALUES (%s, %s)",
                [(task["id"], lid) for lid in label_ids],
            )
    return _label_task(task["id"])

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