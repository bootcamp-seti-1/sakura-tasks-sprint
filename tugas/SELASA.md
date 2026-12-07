# Tugas Selasa, 8 Desember (1 jam)

## Semua orang: siapkan laptop (±30 menit)

1. Terima undangan repo di GitHub, lalu clone.
2. `bash db/reset.sh <user_mysql>`
3. API: `cd api`, `cp .env.example .env`, isi password, `uv run --env-file .env fastapi dev main.py`
4. Web (terminal baru): `cd web`, `cp .env.example .env`, `npm install`, `npm run dev`

**Berhasil kalau:** `http://localhost:5173` menampilkan daftar tugas.

## Lalu mulai tugas pertama (±30 menit)

Duduk dengan pasanganmu. Hari ini cukup **mulai**, boleh diselesaikan besok.

| Pasangan | BE | Tugas pertama BE | FE | Tugas pertama FE |
| --- | --- | --- | --- | --- |
| Cari tugas | P02 | Cari judul lewat `q` | P07 | Kotak cari dan tombol |
| Komentar | P03 | File migrasi tabel `comments` | P08 | Tombol dan panel komentar |
| Label | P04 | File migrasi tabel label | P09 | Form buat label |
| Dashboard | P05 | Jumlah tugas per status | P10 | Kartu angka |

FE belum perlu menunggu BE. Pakai data palsu dulu.

**P03 dan P04:** buka PR migrasi hari ini juga kalau sempat.
