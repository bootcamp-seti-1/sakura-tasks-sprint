import csv
import io
from fastapi import APIRouter, File, HTTPException, Query, Response, UploadFile
from pydantic import ValidationError

from db import execute, fetch_all, fetch_one, insert, insert_many
from schemas import Status, Task, TaskCreate, TaskUpdate

router = APIRouter(prefix="/v1/tasks", tags=["tasks"])

KOLOM = "id, project_id, title, status, priority, due_date, created_at"


def cari_task(task_id: int) -> dict:
    task = fetch_one(f"SELECT {KOLOM} FROM tasks WHERE id = %s", (task_id,))
    if task is None:
        raise HTTPException(status_code=404, detail=f"Task {task_id} tidak ditemukan")
    return task


def pastikan_project_ada(project_id: int) -> None:
    if fetch_one("SELECT id FROM projects WHERE id = %s", (project_id,)) is None:
        raise HTTPException(status_code=400, detail=f"Project {project_id} tidak ada")


@router.get("/ekspor.csv")
def ekspor_tugas_csv():
    tasks = fetch_all(f"SELECT {KOLOM} FROM tasks ORDER BY id")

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

        if fetch_one("SELECT id FROM projects WHERE id = %s", (payload.project_id,)) is None:
            kesalahan.append({
                "baris": nomor_baris,
                "pesan": f"Project {payload.project_id} tidak ada",
            })
            continue

        data_valid.append(payload)

    if kesalahan:
        raise HTTPException(status_code=422, detail={"kesalahan": kesalahan})

    rows_params = [
        (item.project_id, item.title, item.status, item.priority, item.due_date)
        for item in data_valid
    ]
    insert_many(
        "INSERT INTO tasks (project_id, title, status, priority, due_date) "
        "VALUES (%s, %s, %s, %s, %s)",
        rows_params,
    )

    return {"diimpor": len(data_valid)}


@router.get("", response_model=list[Task])
def daftar_task(
    status: Status | None = None,
    priority: int | None = Query(default=None, ge=1, le=3),
    limit: int = Query(default=10, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
):
    syarat = []
    params = []
    if status is not None:
        syarat.append("status = %s")
        params.append(status)
    if priority is not None:
        syarat.append("priority = %s")
        params.append(priority)

    where = f"WHERE {' AND '.join(syarat)}" if syarat else ""
    sql = f"SELECT {KOLOM} FROM tasks {where} ORDER BY id LIMIT %s OFFSET %s"
    params += [limit, offset]
    return fetch_all(sql, tuple(params))


@router.get("/{task_id}", response_model=Task)
def detail_task(task_id: int):
    return cari_task(task_id)


@router.post("", response_model=Task, status_code=201)
def buat_task(body: TaskCreate):
    pastikan_project_ada(body.project_id)
    id_baru = insert(
        "INSERT INTO tasks (project_id, title, status, priority, due_date) "
        "VALUES (%s, %s, %s, %s, %s)",
        (body.project_id, body.title, body.status, body.priority, body.due_date),
    )
    return cari_task(id_baru)


@router.put("/{task_id}", response_model=Task)
def ganti_task(task_id: int, body: TaskCreate):
    cari_task(task_id)
    pastikan_project_ada(body.project_id)
    execute(
        "UPDATE tasks SET project_id = %s, title = %s, status = %s, "
        "priority = %s, due_date = %s WHERE id = %s",
        (body.project_id, body.title, body.status, body.priority, body.due_date, task_id),
    )
    return cari_task(task_id)


@router.patch("/{task_id}", response_model=Task)
def ubah_sebagian_task(task_id: int, body: TaskUpdate):
    cari_task(task_id)
    perubahan = body.model_dump(exclude_unset=True)

    # Hanya due_date yang boleh dikosongkan (kolomnya NULL di MySQL).
    tidak_boleh_null = [k for k, v in perubahan.items() if v is None and k != "due_date"]
    if tidak_boleh_null:
        raise HTTPException(
            status_code=422,
            detail=f"Field {', '.join(tidak_boleh_null)} tidak boleh null",
        )
    if "project_id" in perubahan:
        pastikan_project_ada(perubahan["project_id"])

    if perubahan:
        # Nama kolom aman disusun dengan f-string karena hanya berasal dari
        # field TaskUpdate (extra="forbid"). NILAI tetap lewat %s.
        set_sql = ", ".join(f"{kolom} = %s" for kolom in perubahan)
        execute(
            f"UPDATE tasks SET {set_sql} WHERE id = %s",
            (*perubahan.values(), task_id),
        )
    return cari_task(task_id)


@router.delete("/{task_id}", status_code=204)
def hapus_task(task_id: int):
    jumlah = execute("DELETE FROM tasks WHERE id = %s", (task_id,))
    if jumlah == 0:
        raise HTTPException(status_code=404, detail=f"Task {task_id} tidak ditemukan")