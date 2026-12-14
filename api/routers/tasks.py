from typing import Literal
from fastapi import APIRouter, HTTPException, Query

from db import execute, fetch_all, fetch_one, insert
from schemas import Status, Task, TaskCreate, TaskUpdate

router = APIRouter(prefix="/v1/tasks", tags=["tasks"])

KOLOM = "id, project_id, title, status, priority, due_date, created_at"

TRANSISI_STATUS = {
    "todo": {"doing"},
    "doing": {"done", "todo"},
    "done": {"doing"},
}


def cari_task(task_id: int) -> dict:
    task = fetch_one(f"SELECT {KOLOM} FROM tasks WHERE id = %s", (task_id,))
    if task is None:
        raise HTTPException(status_code=404, detail=f"Task {task_id} tidak ditemukan")
    return task


def pastikan_project_ada(project_id: int) -> None:
    if fetch_one("SELECT id FROM projects WHERE id = %s", (project_id,)) is None:
        raise HTTPException(status_code=400, detail=f"Project {project_id} tidak ada")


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
    priority: int | None = Query(default=None, ge=1, le=3),
    q: str | None = None,
    limit: int = Query(default=10, ge=1, le=100),
    project_id: int | None = Query(default=None, ge=1),
    sort: Literal["id", "due_date", "priority"] = "id",
    order: Literal["asc", "desc"] = "asc",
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
    task_lama = cari_task(task_id)
    pastikan_project_ada(body.project_id)
    validasi_perubahan_status(task_lama, body.status, body.project_id)
    execute(
        "UPDATE tasks SET project_id = %s, title = %s, status = %s, "
        "priority = %s, due_date = %s WHERE id = %s",
        (body.project_id, body.title, body.status, body.priority, body.due_date, task_id),
    )
    return cari_task(task_id)


@router.patch("/{task_id}", response_model=Task)
def ubah_sebagian_task(task_id: int, body: TaskUpdate):
    task_lama = cari_task(task_id)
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

    status_tujuan = perubahan.get("status", task_lama["status"])
    project_tujuan = perubahan.get("project_id", task_lama["project_id"])
    validasi_perubahan_status(task_lama, status_tujuan, project_tujuan)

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
