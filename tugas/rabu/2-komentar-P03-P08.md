# Komentar Tugas

**Rabu** (mulai Selasa) · **BE: P03** · **FE: P08**

## Ceritanya

Raka mengerjakan "Hitung kembalian" dan bertanya soal pembulatan di chat grup. Seminggu kemudian jawabannya tenggelam. Ia ingin diskusi menempel di tugasnya.

## Keadaan sekarang

Belum ada tabel, endpoint, maupun tampilan komentar.

## Kesepakatan data

**Menambah:** `POST /v1/tasks/4/comments`

```json
{"author": "Raka", "body": "Pembulatan ke ratusan terdekat?"}
```

Jawaban `201`:

```json
{"id": 1, "task_id": 4, "author": "Raka", "body": "Pembulatan ke ratusan terdekat?", "created_at": "2026-12-09T09:00:00"}
```

**Melihat:** `GET /v1/tasks/4/comments` menghasilkan daftar objek seperti di atas.

---

## P03: Backend

### 1. Tabel

File baru: `db/migrations/001-komentar.sql`

| Kolom | Tipe | Keterangan |
| --- | --- | --- |
| `id` | angka, auto increment | kunci utama |
| `task_id` | angka, wajib | foreign key ke `tasks`, `ON DELETE CASCADE` |
| `author` | `VARCHAR(50)`, wajib | |
| `body` | `VARCHAR(500)`, wajib | |
| `created_at` | `TIMESTAMP` | otomatis |

Jalankan `bash db/reset.sh <user>` untuk mencobanya. **Buka PR migrasi ini lebih dulu**, terpisah dari yang lain.

### 2. Tambah komentar

File baru: `api/routers/comments.py`. Daftarkan di `api/main.py` seperti router lain.

- Buat `CommentCreate` di `api/schemas.py`, turunan `Masukan`: `author` 1–50, `body` 1–500. Karena `Masukan` memangkas spasi, isi yang hanya spasi otomatis ditolak.
- Tugas harus ada. Pakai `cari_task` dari `routers/tasks.py`, yang sudah membalas `404`.
- Simpan dengan `insert`, lalu ambil lagi dengan `fetch_one` dan kembalikan.

### 3. Lihat komentar

- Periksa dulu tugasnya ada.
- Urutkan terlama di atas: `ORDER BY created_at, id`.
- Tugas tanpa komentar menghasilkan `[]`.

---

## P08: Frontend

File: `web/src/api.js`, `web/src/components/TaskItem.jsx`, dan file baru `web/src/components/CommentPanel.jsx`.

### 1. Tombol Komentar

- Di tiap tugas ada tombol **Komentar** yang membuka dan menutup panel di bawahnya.

### 2. Daftar komentar

- Buat `getComments(taskId)` di `api.js`.
- Komentar dimuat saat panel dibuka, bukan saat halaman dibuka.
- Tampilkan nama, isi, dan waktu. Ada keadaan "Memuat…" dan "Belum ada komentar".

### 3. Form tambah

- Input nama, kotak isi, tombol **Kirim**.
- Setelah terkirim, isi dikosongkan dan daftar dimuat ulang. Nama boleh tetap.
- Tombol mati selama mengirim. Error dari API ditampilkan.
- Contoh pola yang bisa ditiru: `TaskForm.jsx`.

**Selama BE belum jadi:** isi daftar dengan dua komentar palsu sesuai bentuk di atas.

---

## Cara tes

| Lakukan | Harus terjadi |
| --- | --- |
| Buka komentar tugas 4 | "Belum ada komentar" |
| Kirim satu komentar | Langsung muncul |
| Kirim satu lagi | Yang baru di bawah |
| Refresh, buka lagi | Keduanya masih ada |
| Buka komentar tugas 5 | Kosong (tidak tercampur) |
| Kirim isi hanya spasi | Ditolak, ada pesan |
| Di `/docs`, `GET` komentar tugas 999 | `404` |

## Sering salah

- Lupa `app.include_router(...)`, sehingga endpoint tidak muncul di `/docs`.
- Lupa menghapus komentar palsu setelah API jadi.
