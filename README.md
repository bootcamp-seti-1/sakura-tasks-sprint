# Sakura Tasks

Pencatat tugas tim PT Sakura Soft. `api/` (FastAPI), `web/` (React + Vite), `db/` (MySQL), `tugas/` (tugas sprint).

**Mulai dari [tugas/PANDUAN.md](tugas/PANDUAN.md).**

## Menjalankan

Jalankan di Ubuntu (WSL). Butuh MySQL, `uv`, dan Node 22. Database `sakura_db` dan user MySQL-mu harus sudah ada (minggu 3).

```bash
sudo service mysql start
bash db/reset.sh <user_mysql>
```

Terminal 1:

```bash
cd api
cp .env.example .env      # isi user dan password
uv run --env-file .env fastapi dev main.py
```

Terminal 2:

```bash
cd web
cp .env.example .env
npm install
npm run dev
```

Web di http://localhost:5173, dokumentasi API di http://localhost:8000/docs.

## Aturan kerja

- Semua perubahan lewat branch dan pull request, tidak push langsung ke `main`.
- Perubahan database lewat file bernomor di `db/migrations/`.
