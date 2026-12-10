# Mengimpor datetime dan timezone dari standar library Python untuk mencatat waktu penghapusan lunak (deleted_at) secara konsisten.
# Dipakai datetime.now(timezone.utc) agar waktu memiliki acuan zona waktu UTC yang jelas dan seragam.
from datetime import datetime, timezone

# Mengimpor komponen utama FastAPI: APIRouter untuk mengelompokkan route, HTTPException untuk respons error HTTP, dan Query untuk validasi parameter query.
from fastapi import APIRouter, HTTPException, Query

# Mengimpor helper akses database dari db.py.
# Dipakai fungsi yang sama seperti implementasi sebelumnya agar koneksi, parameterized query (%s), dan transaksi konsisten di seluruh router.
from db import execute, fetch_all, fetch_one, insert, transaksi

# Mengimpor skema Pydantic sebagai kontrak validasi input dan format respons JSON.
from schemas import Label, Status, Task, TaskCreate, TaskUpdate, TaskLabelsUpdate

# Membuat router khusus tugas dengan awalan /v1/tasks dan tag "tasks" untuk dokumentasi otomatis.
router = APIRouter(prefix="/v1/tasks", tags=["tasks"])

# Mendefinisikan daftar kolom yang diambil dari tabel tasks, termasuk deleted_at.
# Dipakai konstanta terpusat agar daftar kolom seragam dan tidak berulang; menyertakan deleted_at agar status hapus lunak konsisten.
KOLOM = "id, project_id, title, status, priority, due_date, created_at, deleted_at"


# Mengambil satu tugas yang masih aktif (belum masuk ke tempat sampah).
# Dipakai syarat deleted_at IS NULL agar tugas yang sudah dihapus lunak tidak dianggap aktif dan mengembalikan 404 saat dicari sebagai tugas aktif.
# Tidak memakai SELECT tanpa deleted_at IS NULL karena tugas di tempat sampah harus tersembunyi dari alur tugas aktif.
def cari_task(task_id: int) -> dict:
    task = fetch_one(
        f"SELECT {KOLOM} FROM tasks WHERE id = %s AND deleted_at IS NULL",
        (task_id,),
    )
    if task is None:
        raise HTTPException(status_code=404, detail=f"Task {task_id} tidak ditemukan")
    return task


# Memastikan project_id merujuk ke project yang benar-benar ada sebelum membuat atau memindahkan tugas.
# Dipakai pengecekan eksplisit agar pesan error 400 jelas sebelum operasi tulis ke tabel tasks.
def pastikan_project_ada(project_id: int) -> None:
    if fetch_one("SELECT id FROM projects WHERE id = %s", (project_id,)) is None:
        raise HTTPException(status_code=400, detail=f"Project {project_id} tidak ada")


# Endpoint /sampah diletakkan SEBELUM /{task_id}.
# Wajib diletakkan di atas /{task_id} karena jika di bawah, FastAPI akan mencoba mengurai kata "sampah" sebagai integer task_id dan membalas 422.
@router.get("/sampah", response_model=list[Task])
def daftar_sampah():
    # Mengambil hanya baris dengan deleted_at IS NOT NULL (sudah masuk tempat sampah).
    # Diurutkan berdasarkan deleted_at DESC agar tugas yang paling baru dihapus muncul paling atas.
    return fetch_all(
        f"SELECT {KOLOM} FROM tasks WHERE deleted_at IS NOT NULL ORDER BY deleted_at DESC, id DESC"
    )


# Endpoint daftar tugas aktif dengan filter opsional status, priority, serta paginasi limit dan offset.
@router.get("", response_model=list[Task])
def daftar_task(
    status: Status | None = None,
    priority: int | None = Query(default=None, ge=1, le=3),
    limit: int = Query(default=10, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
):
    # Menyertakan deleted_at IS NULL sejak awal agar tugas di tempat sampah tidak muncul pada daftar tugas aktif.
    syarat = ["deleted_at IS NULL"]
    params = []

    if status is not None:
        syarat.append("status = %s")
        params.append(status)
    if priority is not None:
        syarat.append("priority = %s")
        params.append(priority)

    # Menyusun klausa WHERE secara dinamis menggunakan placeholder %s untuk mencegah SQL injection.
    # Tidak menggabungkan nilai input langsung ke string SQL.
    where = f"WHERE {' AND '.join(syarat)}"
    sql = f"SELECT {KOLOM} FROM tasks {where} ORDER BY id LIMIT %s OFFSET %s"
    params += [limit, offset]
    return fetch_all(sql, tuple(params))


# Endpoint detail satu tugas aktif berdasarkan task_id.
@router.get("/{task_id}", response_model=Task)
def detail_task(task_id: int):
    # Menggunakan cari_task agar tugas yang sudah dihapus lunak juga mengembalikan 404.
    return cari_task(task_id)


# Endpoint membuat tugas baru.
@router.post("", response_model=Task, status_code=201)
def buat_task(body: TaskCreate):
    pastikan_project_ada(body.project_id)
    id_baru = insert(
        "INSERT INTO tasks (project_id, title, status, priority, due_date) "
        "VALUES (%s, %s, %s, %s, %s)",
        (body.project_id, body.title, body.status, body.priority, body.due_date),
    )
    return cari_task(id_baru)


# Endpoint mengganti seluruh field utama tugas aktif via PUT.
@router.put("/{task_id}", response_model=Task)
def ganti_task(task_id: int, body: TaskCreate):
    cari_task(task_id)
    pastikan_project_ada(body.project_id)
    # Menambahkan AND deleted_at IS NULL pada UPDATE sebagai pengaman tambahan agar tugas di tempat sampah tidak ikut diubah.
    execute(
        "UPDATE tasks SET project_id = %s, title = %s, status = %s, "
        "priority = %s, due_date = %s WHERE id = %s AND deleted_at IS NULL",
        (body.project_id, body.title, body.status, body.priority, body.due_date, task_id),
    )
    return cari_task(task_id)


# Endpoint mengubah sebagian field tugas aktif via PATCH.
@router.patch("/{task_id}", response_model=Task)
def ubah_sebagian_task(task_id: int, body: TaskUpdate):
    cari_task(task_id)
    # Menggunakan exclude_unset=True agar hanya field yang benar-benar dikirim klien yang diproses.
    perubahan = body.model_dump(exclude_unset=True)

    # Mencegah nilai None pada field yang tidak boleh null di database (kecuali due_date).
    tidak_boleh_null = [k for k, v in perubahan.items() if v is None and k != "due_date"]
    if tidak_boleh_null:
        raise HTTPException(
            status_code=422,
            detail=f"Field {', '.join(tidak_boleh_null)} tidak boleh null",
        )
    if "project_id" in perubahan:
        pastikan_project_ada(perubahan["project_id"])

    if perubahan:
        # Nama kolom berasal dari field TaskUpdate yang sudah divalidasi skema, sedangkan nilainya dikirim lewat parameter %s.
        set_sql = ", ".join(f"{kolom} = %s" for kolom in perubahan)
        execute(
            f"UPDATE tasks SET {set_sql} WHERE id = %s AND deleted_at IS NULL",
            (*perubahan.values(), task_id),
        )
    return cari_task(task_id)


# Endpoint hapus lunak (soft delete): mengisi kolom deleted_at alih-alih menghapus baris secara permanen.
# Dipakai soft delete agar tugas bisa dipulihkan kembali dari tempat sampah; tidak memakai DELETE FROM tasks agar data tidak hilang selamanya.
@router.delete("/{task_id}", status_code=204)
def hapus_task(task_id: int):
    # Memastikan tugas ada dan belum berada di tempat sampah; jika sudah di sampah, cari_task melempar 404.
    task = cari_task(task_id)

    # Mengonversi waktu UTC ke naive datetime agar selaras dengan kolom TIMESTAMP di MySQL.
    waktu_hapus = datetime.now(timezone.utc).replace(tzinfo=None)
    jumlah = execute(
        "UPDATE tasks SET deleted_at = %s WHERE id = %s AND deleted_at IS NULL",
        (waktu_hapus, task_id),
    )
    if jumlah == 0:
        raise HTTPException(status_code=404, detail=f"Task {task_id} tidak ditemukan")

    # --- RUANG KOORDINASI DENGAN P08 (RIWAYAT) ---
    # P08 mencatat riwayat pada alur hapus_task.
    # Letakkan pemanggilan fungsi/pencatatan riwayat milik P08 di bagian ini (setelah cari_task dan UPDATE deleted_at berhasil),
    # bukan sebelum validasi, agar tugas yang tidak ada atau sudah di sampah (404) tidak tercatat sebagai riwayat penghapusan baru.
    # Contoh integrasi saat digabung dengan P08:
    # catat_riwayat_hapus(task_id=task["id"], title=task["title"], deleted_at=waktu_hapus)


# Endpoint memulihkan tugas dari tempat sampah kembali ke daftar tugas aktif.
@router.post("/{task_id}/pulihkan", response_model=Task)
def pulihkan_task(task_id: int):
    # Memeriksa apakah tugas benar-benar ada di tempat sampah (deleted_at IS NOT NULL).
    # Jika tugas tidak ada atau tidak berada di sampah, kembalikan 404 sesuai ketentuan P09.
    task_sampah = fetch_one(
        f"SELECT {KOLOM} FROM tasks WHERE id = %s AND deleted_at IS NOT NULL",
        (task_id,),
    )
    if task_sampah is None:
        raise HTTPException(status_code=404, detail=f"Task {task_id} tidak ditemukan di tempat sampah")

    # Mengosongkan kembali deleted_at menjadi NULL agar tugas kembali berstatus aktif.
    execute(
        "UPDATE tasks SET deleted_at = NULL WHERE id = %s",
        (task_id,),
    )
    return cari_task(task_id)


# Endpoint mengambil daftar label yang menempel pada satu tugas aktif.
@router.get("/{task_id}/labels", response_model=list[Label])
def label_milik_task(task_id: int):
    """Daftar label yang menempel di satu tugas."""
    cari_task(task_id)

    return fetch_all(
        "SELECT l.id, l.name, l.color "
        "FROM labels l "
        "JOIN task_labels tl ON tl.label_id = l.id "
        "WHERE tl.task_id = %s "
        "ORDER BY l.id",
        (task_id,),
    )


# Endpoint mengganti seluruh label yang menempel pada tugas aktif dengan daftar label_ids baru.
@router.put("/{task_id}/labels", response_model=list[Label])
def ganti_label_task(task_id: int, body: TaskLabelsUpdate):
    """Ganti SELURUH label tugas dengan daftar `label_ids`."""
    cari_task(task_id)
    # Menghilangkan duplikasi ID dengan tetap mempertahankan urutan kemunculan pertama.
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
            raise HTTPException(
                status_code=400,
                detail=f"Label ids tidak ditemukan: {hilang}",
            )

    # Menggunakan blok transaksi agar penghapusan label lama dan penyisipan label baru bersifat atomik (satu kesatuan).
    # Tidak menjalankan DELETE dan INSERT terpisah tanpa transaksi agar tidak setengah jalan jika terjadi error.
    with transaksi() as cur:
        cur.execute("DELETE FROM task_labels WHERE task_id = %s", (task_id,))
        if label_ids:
            cur.executemany(
                "INSERT INTO task_labels (task_id, label_id) VALUES (%s, %s)",
                [(task_id, lid) for lid in label_ids],
            )

    return label_milik_task(task_id) 