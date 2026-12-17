# Hari 2 — Hands-on: debugging dan logging

Ikuti langkahnya berurutan, ketik persis, dan cocokkan hasilmu di setiap titik cek. Penjelasan disampaikan trainer sambil mengetik.

**Minggu 8** (Testing, Debugging, dan Logging)

Kemarin tesmu membuktikan keluhan klien: tugas di tempat sampah masih dihitung. Masalah kedua belum selesai: waktu klien melapor, **tidak ada catatan apa pun** yang menunjukkan kapan tugas itu dihapus. Mas Bayu menambah dua aturan:

> "Setiap bug ditutup dengan tes supaya tidak muncul lagi. Dan API harus bisa bercerita."

## Hasil akhir yang dikejar hari ini

```text
sakura-tasks-sprint/  (branch minggu8-p00)
  api/
    routers/                    tiga bug sampah sudah diperbaiki
    logging_config.py           format log dengan ID permintaan
    main.py                     + middleware, print diganti log
    tests/test_logging.py       tes untuk log
  docs/CATATAN-BUG.md           buku catatan bug
```

## Persiapan sebelum mulai

- [ ] Hari 1 selesai: `uv run pytest` lulus dan tiga tes `test_sampah.py` gagal (kalau belum, pakai jalur kejar Hari 1)
- [ ] Semua perintah diketik di `~/sakura-tasks-sprint/api`, di branch `minggu8-p00`
- [ ] VS Code punya ekstensi **Python** (dari Microsoft)

## Peta Hari 2 (120 menit)

| Bagian | Isi | Menit |
| --- | --- | --- |
| G | Metode debugging dan membaca traceback | 15 |
| H | Memperbaiki bug dari klien | 35 |
| I | Debugger VS Code | 15 |
| J | Logging di API | 30 |
| K | Menguji log dan membaca log | 10 |
| L | Cakupan tes | 10 |
| M | Simpan ke Git dan GitHub | 5 |

---

## Bagian G — Metode debugging dan traceback (15 menit)

### G1 — Lima langkah

| # | Langkah | Pertanyaan |
| --- | --- | --- |
| 1 | **Reproduksi** | Bisakah aku memicu bug ini sesuai pesanan? |
| 2 | **Persempit** | Di bagian mana bug pasti ada, di mana pasti tidak? |
| 3 | **Hipotesis** | Apa **satu** dugaan penyebab yang bisa dibuktikan salah? |
| 4 | **Uji** | Bukti apa yang membenarkan atau menyalahkannya? |
| 5 | **Perbaiki dan jaga** | Tes apa yang akan menjerit kalau bug ini kembali? |

Aturan emas: **ubah satu hal pada satu waktu**, dan percaya bukti, bukan keyakinan.

### G2 — Membaca traceback dari bawah

```text
Traceback (most recent call last):
  File "/home/p00/sakura-tasks-sprint/api/main.py", line 6, in <module>
    from routers import comments, labels, projects, statistik, tasks
  File "/home/p00/sakura-tasks-sprint/api/routers/projects.py", line 3, in <module>
    from db import fetch_all, fetch_one
  File "/home/p00/sakura-tasks-sprint/api/db.py", line 11, in <module>
    "user": os.environ["DB_USER"],
KeyError: 'DB_USER'
```

| Urutan baca | Yang dicari | Dari contoh di atas |
| --- | --- | --- |
| 1. Baris terakhir | Jenis error dan pesannya | `KeyError: 'DB_USER'` |
| 2. Naik | Baris **kode milikmu** terdekat dengan error | `db.py` baris 11 |
| 3. Naik lagi | Siapa yang memanggilnya | `main.py` → `routers` → `db` |
| 4. Hipotesis | Kenapa bisa begitu? | `.env` tidak terbaca (lupa `--env-file`) |

---

## Bagian H — Memperbaiki bug dari klien (35 menit)

Tiga tes kemarin gagal. Kerjakan dengan lima langkah, **satu bug pada satu waktu**.

```text
uv run --env-file .env.test pytest -m integration -v
```

### H1 — Contoh bersama: statistik

1. **Reproduksi:** tes `test_tugas_di_sampah_tidak_dihitung_statistik` gagal, `assert 5 == 4`.
2. **Persempit:** `test_alur` membuktikan `DELETE` bekerja (detailnya `404`). Berarti yang salah ada di cara **membaca**: `routers/statistik.py`.
3. **Hipotesis:** query-nya tidak menyaring `deleted_at`.
4. **Uji:** baca ketiga query di berkas itu. Cocok: tidak satu pun menyebut `deleted_at`.
5. **Perbaiki dan jaga:** tambahkan syaratnya. Tesnya sudah ada.

Query pertama menjadi:

```python
    rows_status = fetch_all(
        "SELECT status, COUNT(*) AS jumlah FROM tasks WHERE deleted_at IS NULL GROUP BY status"
    )
```

Jalankan tesnya lagi: lulus. Tapi `statistik.py` punya **tiga** query. Dua lainnya (progres proyek dan tugas terlambat) punya bug yang sama, dan **belum ada tesnya**.

- Tulis tes yang gagal **dulu** untuk masing-masing.
- Pada `LEFT JOIN`, taruh `t.deleted_at IS NULL` di bagian `ON`, bukan `WHERE`. Kalau di `WHERE`, proyek yang semua tugasnya terhapus ikut hilang dari daftar.

### H2 — Ringkasan proyek dan ekspor

Selesaikan dua tes yang masih gagal. Petunjuk: `routers/projects.py` dan fungsi `ekspor_tugas_csv`.

Sambil di `projects.py`: apakah `GET /v1/projects/{id}/tasks` juga memuat tugas terhapus? Buktikan dengan tes.

### H3 — Cari yang lain

Kenapa bug ini lolos? Cari semua query yang membaca tabel `tasks`:

```text
grep -rn "FROM tasks\|JOIN tasks" routers
```

### H4 — Buku catatan bug

**File:** `docs/CATATAN-BUG.md` di akar repo (baru). Satu baris per bug, penyebab ditulis sebagai **kalimat lengkap**.

```text
| # | Gejala | Lokasi | Penyebab sebenarnya | Perbaikan | Tes yang menjaga |
| --- | --- | --- | --- | --- | --- |
| 1 | todo di dashboard tidak berkurang | routers/statistik.py | Query menghitung semua baris, padahal hapus hanya mengisi deleted_at. | tambah deleted_at IS NULL | test_tugas_di_sampah_tidak_dihitung_statistik |
```

Masukkan juga bug `db/reset.sh` dari kemarin.

### Titik cek H

- [ ] Semua tes integrasi lulus
- [ ] `CATATAN-BUG.md` memuat minimal empat bug

---

## Bagian I — Debugger VS Code (15 menit)

`print` memaksamu menebak di mana harus mencetak. Debugger menghentikan program di baris pilihanmu, lalu kamu melihat **semua** variabel.

**Ketik di terminal:**

```text
code ~/sakura-tasks-sprint/api
```

Tekan `Ctrl+Shift+P`, pilih `Python: Select Interpreter`, lalu pilih `.venv/bin/python`.

**File:** `.vscode/launch.json` (baru, tidak ikut ke Git)

**Isi file:**

```json
{
  "version": "0.2.0",
  "configurations": [
    {
      "name": "API Sakura (debug)",
      "type": "debugpy",
      "request": "launch",
      "module": "uvicorn",
      "args": ["main:app", "--port", "8000"],
      "cwd": "${workspaceFolder}",
      "envFile": "${workspaceFolder}/.env.test",
      "justMyCode": true
    }
  ]
}
```

Server memakai `.env.test`, jadi datanya dari `sakura_test` dan **data lamamu aman**. Isi dulu datanya (dari folder `api/`):

```text
bash ../db/reset.sh sakura_p00 sakura_test
```

1. Buka `routers/tasks.py`, di fungsi `daftar_task` klik margin kiri di baris `where = "WHERE " + ...` sampai muncul **titik merah**.
2. Tekan `F5`.
3. Di terminal lain: `curl "http://localhost:8000/v1/tasks?status=done&priority=1"`

**Yang harus muncul di layar:** `curl` menggantung, VS Code menyorot baris itu. Di panel **Variables** terlihat `status`, `priority`, `syarat`, dan `params`.

| Tombol | Fungsi |
| --- | --- |
| `F5` | Lanjut sampai breakpoint berikutnya |
| `F10` | Jalankan baris ini, jangan masuk fungsi |
| `F11` | Masuk ke fungsi |
| `Shift+F5` | Hentikan debug |

4. Coba tab **Debug Console**: ketik `len(params)` saat program berhenti.
5. Klik kanan titik merah, **Edit Breakpoint → Expression**, ketik `priority == 3`. Sekarang hanya berhenti kalau prioritasnya 3.

Selesai: hapus breakpoint dan hentikan debug (`Shift+F5`).

### Titik cek I

- [ ] Program berhenti di breakpoint dan aku melihat isi `params`
- [ ] Aku mencoba breakpoint bersyarat

---

## Bagian J — Logging di API (30 menit)

Di server, kamu tidak bisa menempelkan debugger pada kejadian yang sudah lewat. Yang tersisa hanya **log**.

| Level | Dipakai untuk | Contoh |
| --- | --- | --- |
| `DEBUG` | Detail saat menelusuri | filter yang dipakai |
| `INFO` | Peristiwa normal yang penting | `tugas dibuat id=9` |
| `WARNING` | Tidak biasa, aplikasi masih jalan | `tugas tidak ditemukan id=99` |
| `ERROR` | Operasi gagal | database mati |
| `CRITICAL` | Aplikasi tidak bisa lanjut | konfigurasi wajib hilang |

Tiga aturan: **jangan f-string** di panggilan log (`log.info("id=%s", x)`), **jangan catat rahasia** (password, token), dan **satu peristiwa satu baris** dengan konteks cukup.

### J1 — Konfigurasi

**File:** `logging_config.py` (baru)

**Isi file:**

```python
import contextvars
import logging
import os
import sys

# ID permintaan yang sedang diproses; "-" bila di luar permintaan.
request_id_var = contextvars.ContextVar("request_id", default="-")

FORMAT = "%(asctime)s %(levelname)-8s %(name)s [%(request_id)s] | %(message)s"


class FilterRequestId(logging.Filter):
    def filter(self, record):
        record.request_id = request_id_var.get()
        return True


def setup_logging():
    """Siapkan logger 'sakura'. Aman dipanggil berkali-kali."""
    logger = logging.getLogger("sakura")
    logger.setLevel(os.environ.get("LOG_LEVEL", "INFO").upper())
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(logging.Formatter(FORMAT))
        handler.addFilter(FilterRequestId())
        logger.addHandler(handler)
    return logger
```

### J2 — Middleware: mencatat tiap permintaan

Di `main.py`, **tambahkan impor** di atas:

```python
import logging
import time
import uuid

from logging_config import request_id_var, setup_logging
```

Tepat **sebelum** baris `@app.exception_handler(...)`, tambahkan:

```python
setup_logging()
log_http = logging.getLogger("sakura.http")
log_db = logging.getLogger("sakura.db")


@app.middleware("http")
async def catat_permintaan(request: Request, call_next):
    id_permintaan = uuid.uuid4().hex[:8]
    request_id_var.set(id_permintaan)
    mulai = time.perf_counter()
    respons = await call_next(request)
    durasi_ms = (time.perf_counter() - mulai) * 1000
    log_http.info(
        "%s %s -> %s (%.1f ms)",
        request.method,
        request.url.path,
        respons.status_code,
        durasi_ms,
    )
    respons.headers["X-Request-ID"] = id_permintaan
    return respons
```

Di fungsi `database_bermasalah`, **ganti** baris `print(...)` menjadi:

```python
    log_db.error("%s %s: %s", request.method, request.url.path, exc, exc_info=exc)
```

`exc_info=exc` menyertakan traceback di log, sedangkan pengguna tetap hanya melihat pesan umum.

### J3 — Log kejadian

Di `routers/tasks.py`, tambahkan `import logging` di atas, lalu `log = logging.getLogger("sakura.tasks")` setelah baris `router = APIRouter(...)`. Kemudian tambahkan baris log ini, **pesannya persis**:

| Fungsi | Tempatnya | Baris |
| --- | --- | --- |
| `ambil_task` | sebelum `raise` | `log.warning("tugas tidak ditemukan id=%s", task_id)` |
| `buat_task` | setelah `catat` | `log.info("tugas dibuat id=%s project=%s", id_baru, body.project_id)` |
| `hapus_task` | setelah `catat` | `log.info("tugas dipindah ke sampah id=%s", task_id)` |
| `pulihkan_task` | setelah `execute` | `log.info("tugas dipulihkan id=%s", task["id"])` |

### J4 — Coba

**Terminal 1:**

```text
uv run --env-file .env.test fastapi dev main.py
```

**Terminal 2:**

```text
curl -s -D - http://localhost:8000/v1/tasks/999
```

**Yang harus muncul di layar** (di Terminal 1; waktu dan ID berbeda):

```text
2026-12-15 10:21:12,904 WARNING  sakura.tasks [7be04a55] | tugas tidak ditemukan id=999
2026-12-15 10:21:12,905 INFO     sakura.http [7be04a55] | GET /v1/tasks/999 -> 404 (2.8 ms)
```

Di Terminal 2 ada header `x-request-id` dengan ID yang sama.

Sekarang **matikan MySQL** (`sudo service mysql stop`), panggil `curl -s http://localhost:8000/v1/tasks`, lalu lihat Terminal 1. Nyalakan lagi (`sudo service mysql start`).

**Dibahas trainer:** pengguna hanya melihat "Terjadi masalah di database", developer melihat baris `ERROR` lengkap dengan traceback. `request_id` menghubungkan keduanya.

### Titik cek J

- [ ] Tiap permintaan menghasilkan satu baris `INFO sakura.http`
- [ ] Respons punya header `X-Request-ID`
- [ ] Database mati menghasilkan `ERROR` dengan traceback

---

## Bagian K — Menguji dan membaca log (10 menit)

Log adalah **perilaku**. Kalau tidak dites, ia hilang diam-diam saat kode dirombak. `caplog` adalah fixture pytest yang menangkap log.

**File:** `tests/test_logging.py` (baru)

**Isi file:**

```python
import logging


def test_tugas_tidak_ada_dicatat_sebagai_warning(client, monkeypatch, caplog):
    monkeypatch.setattr("routers.tasks.fetch_one", lambda sql, params=(): None)

    with caplog.at_level(logging.WARNING, logger="sakura"):
        respons = client.get("/v1/tasks/99")

    assert respons.status_code == 404
    assert "tugas tidak ditemukan id=99" in caplog.text


def test_permintaan_dicatat_dan_memberi_header_id(client, monkeypatch, buat_baris, caplog):
    monkeypatch.setattr("routers.tasks.fetch_one", lambda sql, params=(): buat_baris())

    with caplog.at_level(logging.INFO, logger="sakura.http"):
        respons = client.get("/v1/tasks/1")

    assert "GET /v1/tasks/1 -> 200" in caplog.text
    assert len(respons.headers["X-Request-ID"]) == 8
```

```text
uv run pytest
```

### K2 — Membaca log

Simpan log ke berkas sambil tetap melihatnya:

```text
uv run --env-file .env.test fastapi dev main.py 2>&1 | tee api.log
```

| Pertanyaan | Perintah |
| --- | --- |
| Semua `WARNING` dan `ERROR` | `grep -E "WARNING\|ERROR" api.log` |
| Berapa yang `404`? | `grep -c -- "-> 404" api.log` |
| Seluruh jejak satu permintaan | `grep "7be04a55" api.log` |

### Titik cek K

- [ ] Dua tes log lulus
- [ ] Aku bisa menelusuri satu permintaan dengan `grep`

---

## Bagian L — Cakupan tes (10 menit)

*Coverage* menunjukkan baris mana yang **dijalankan** oleh tes. Pakai sebagai **senter untuk mencari bagian gelap**, bukan nilai yang dikejar: baris yang dijalankan belum tentu diperiksa hasilnya.

```text
uv run pytest --cov=. --cov-report=term-missing
```

Lihat kolom `Missing` pada `routers/tasks.py`. Tulis **satu tes** untuk salah satu baris itu, jalankan lagi, dan bandingkan angkanya.

### Titik cek L

- [ ] Aku bisa membaca kolom `Missing`
- [ ] Cakupan `routers/tasks.py` naik setelah aku menambah tes

---

## Bagian M — Simpan ke Git dan GitHub (5 menit)

**Ketik di terminal** (ganti `p00` dengan ID-mu):

```text
cd ~/sakura-tasks-sprint
```

```text
git add api docs
```

```text
git status
```

Pastikan `.env`, `.env.test`, `.venv`, dan `api.log` **tidak** ada di daftar.

```text
git commit -m "fix(api): sembunyikan tugas di sampah, tambah logging dan tesnya"
```

```text
git push
```

Buka **pull request** dari `minggu8-p00` ke `beforeMain`, minta satu rekan menjalankan kedua perintah tesmu. **Jangan di-merge** sebelum trainer memutuskan PR siapa yang dipakai.

---

## Jika ada masalah

| Yang kamu lihat | Penyebab | Yang dilakukan |
| --- | --- | --- |
| Breakpoint abu-abu / tidak berhenti | Port 8000 dipakai server lain, atau interpreter salah | Matikan server lain, pilih `.venv/bin/python` |
| `No module named uvicorn` | Interpreter bukan `.venv` proyek ini | `Python: Select Interpreter` |
| Baris log dobel | Handler dipasang dua kali | Pakai `setup_logging` persis seperti J1 |
| Tidak ada baris log | Nama logger tidak berawalan `sakura` | Samakan namanya |
| `caplog.text` kosong | `logger=` di `at_level` salah | Pakai `logger="sakura"` |
| Cakupan menghitung `tests/` | Wajar | Lihat baris `routers/` dan `schemas.py` saja |

### Jalur kejar

| Posisi terakhirmu | Lakukan |
| --- | --- |
| Belum selesai H | Selesaikan minimal statistik (H1), sisanya di rumah, lanjut ke J |
| Debugger bermasalah | Lewati I, lanjut ke J |
| Belum selesai J | Salin `logging_config.py` (J1) dan middleware (J2), lewati J3, lanjut ke K (tes pertama akan gagal sampai J3 selesai) |
