from fastapi import APIRouter

from db import fetch_all

router = APIRouter(prefix="/v1/statistik", tags=["statistik"])


@router.get("")
def ambil_statistik():
    # 1. Jumlah per status (mengikuti pola ringkasan_project di projects.py)
    rows_status = fetch_all(
        "SELECT status, COUNT(*) AS jumlah FROM tasks WHERE deleted_at IS NULL GROUP BY status"
    )
    status = {"todo": 0, "doing": 0, "done": 0}
    for r in rows_status:
        if r["status"] in status:
            status[r["status"]] = r["jumlah"]

    # 2. Progres per proyek (1 query dengan LEFT JOIN)
    rows_projects = fetch_all(
        """
        SELECT
            p.id,
            p.name,
            COUNT(t.id) AS total,
            COALESCE(SUM(CASE WHEN t.status = 'done' THEN 1 ELSE 0 END), 0) AS selesai
        FROM projects p
        LEFT JOIN tasks t ON t.project_id = p.id AND t.deleted_at IS NULL
        where t.deleted_at IS NULL
        GROUP BY p.id, p.name
        ORDER BY p.id
        """
    )
    projects = []
    for r in rows_projects:
        total = int(r["total"])
        selesai = int(r["selesai"])
        persen = round((selesai / total) * 100) if total > 0 else 0
        projects.append(
            {
                "id": r["id"],
                "name": r["name"],
                "total": total,
                "selesai": selesai,
                "persen": persen,
            }
        )

    # 3. Tugas terlambat (status bukan 'done' dan due_date sebelum hari ini)
    terlambat = fetch_all(
        """
        SELECT id, project_id, title, due_date
        FROM tasks
        WHERE status != 'done' AND due_date < CURDATE() AND deleted_at IS NULL
        ORDER BY due_date ASC
        """
    )

    return {
        "status": status,
        "projects": projects,
        "terlambat": terlambat,
    }