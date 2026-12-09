# File: routers/labels.py
# Endpoint untuk master label: GET /v1/labels dan POST /v1/labels.

import mysql.connector
from fastapi import APIRouter, HTTPException

from db import fetch_all, fetch_one, insert
from schemas import Label, LabelCreate

router = APIRouter(prefix="/v1/labels", tags=["labels"])


@router.get("", response_model=list[Label])
def daftar_label():
    """Kembalikan semua label, urut berdasarkan id."""
    return fetch_all("SELECT id, name, color FROM labels ORDER BY id")


@router.post("", response_model=Label, status_code=201)
def buat_label(body: LabelCreate):
    """Buat label baru. Nama duplikat -> 409."""
    try:
        id_baru = insert(
            "INSERT INTO labels (name, color) VALUES (%s, %s)",
            (body.name, body.color),
        )
    except mysql.connector.IntegrityError as exc:
        raise HTTPException(
            status_code=409,
            detail=f"Label dengan nama {body.name!r} sudah ada",
        ) from exc

    return fetch_one(
        "SELECT id, name, color FROM labels WHERE id = %s", (id_baru,)
    )