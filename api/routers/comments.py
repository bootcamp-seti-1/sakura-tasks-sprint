from fastapi import APIRouter, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, Response
from fastapi.routing import APIRoute

from db import fetch_all, fetch_one, insert
from routers.tasks import cari_task
from schemas import Comment, CommentCreate

LABEL_FIELD = {
    "author": "Nama pengirim",
    "body": "Isi komentar",
}


def pesan_validasi_komentar(kesalahan: dict) -> dict:
    lokasi = kesalahan.get("loc", ())
    nama = str(lokasi[-1]) if lokasi else "data"
    tipe = kesalahan.get("type", "")

    if nama in ("author", "body"):
        label = LABEL_FIELD[nama]
        konteks = kesalahan.get("ctx", {})
        if tipe in ("missing", "string_too_short"):
            pesan = f"{label} wajib diisi."
        elif tipe == "string_too_long":
            pesan = f"{label} maksimal {konteks.get('max_length')} karakter."
        elif tipe == "string_type":
            pesan = f"{label} harus berupa teks."
        else:
            pesan = f"{label} tidak valid."
    elif nama == "task_id" and tipe in ("int_parsing", "int_type"):
        pesan = "ID tugas harus berupa angka."
    elif tipe == "extra_forbidden":
        pesan = f"Field '{nama}' tidak dikenali. Komentar hanya menerima author dan body."
    else:
        pesan = "Data komentar tidak valid."

    return {"field": nama, "message": pesan}


class CommentRoute(APIRoute):
    def get_route_handler(self):
        route_handler = super().get_route_handler()

        async def handler(request: Request) -> Response:
            try:
                return await route_handler(request)
            except RequestValidationError as exc:
                errors = [pesan_validasi_komentar(error) for error in exc.errors()]
                return JSONResponse(
                    status_code=422,
                    content={
                        "detail": errors[0]["message"],
                        "errors": errors,
                    },
                )

        return handler


router = APIRouter(
    prefix="/v1/tasks",
    tags=["comments"],
    route_class=CommentRoute,
)

KOLOM = "id, task_id, author, body, created_at"


@router.post("/{task_id}/comments", response_model=Comment, status_code=201)
def tambah_komentar(task_id: int, body: CommentCreate):
    cari_task(task_id)
    id_baru = insert(
        "INSERT INTO comments (task_id, author, body) VALUES (%s, %s, %s)",
        (task_id, body.author, body.body),
    )
    return fetch_one(
        f"SELECT {KOLOM} FROM comments WHERE id = %s",
        (id_baru,),
    )


@router.get("/{task_id}/comments", response_model=list[Comment])
def daftar_komentar(task_id: int):
    cari_task(task_id)
    return fetch_all(
        f"SELECT {KOLOM} FROM comments WHERE task_id = %s "
        "ORDER BY created_at, id",
        (task_id,),
    )

