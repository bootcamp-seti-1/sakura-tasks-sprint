# Label Tugas

**Rabu** (mulai Selasa) · **BE: P04** · **FE: P09**

## Ceritanya

Sari ingin melihat mana yang berupa bug dan mana yang mendesak, di proyek mana pun. Ia ingin menempelkan label berwarna seperti `bug` atau `desain` pada tugas. Satu tugas boleh punya banyak label, satu label dipakai banyak tugas.

## Keadaan sekarang

Belum ada label sama sekali.

## Kesepakatan data

| Alamat | Dikirim | Jawaban |
| --- | --- | --- |
| `GET /v1/labels` | | `[{"id": 1, "name": "bug", "color": "#C2406B"}]` |
| `POST /v1/labels` | `{"name": "bug", "color": "#C2406B"}` | `201`, label yang dibuat |
| `GET /v1/tasks/2/labels` | | daftar label milik tugas 2 |
| `PUT /v1/tasks/2/labels` | `{"label_ids": [1, 3]}` | daftar label tugas 2 yang baru |

`PUT` **mengganti seluruh** label tugas. Mengirim `[]` berarti melepas semua.

---

## P04: Backend

### 1. Tabel

File baru: `db/migrations/002-label.sql`

- `labels`: `id`, `name` (`VARCHAR(30)`, wajib, `UNIQUE`), `color` (`CHAR(7)`, wajib).
- `task_labels`: `task_id`, `label_id`. Kunci utamanya gabungan keduanya. Dua-duanya foreign key dengan `ON DELETE CASCADE`.
- Daftar `DROP TABLE` di `db/schema.sql` sudah memuat kedua tabel ini.

Buka PR migrasi ini lebih dulu.

### 2. Lihat dan buat label

File baru: `api/routers/labels.py`, daftarkan di `main.py`.

- Nama 2–30 karakter. Warna harus berbentuk `#RRGGBB` (pakai `pattern` di `Field`).
- Nama kembar: MySQL melempar `mysql.connector.IntegrityError`. Tangkap dan balas `409`. Kalau tidak ditangkap, hasilnya `500`.

### 3. Lihat dan pasang label tugas

- Tugas tidak ada: `404`.
- Sebelum mengubah apa pun, pastikan **semua** `label_ids` ada. Kalau ada satu yang tidak, balas `400`.
- Baru hapus label lama tugas itu, lalu masukkan yang baru.
- Id yang dikirim dua kali jangan membuat error.

---

## P09: Frontend

File: `web/src/api.js`, `TaskItem.jsx`, dan file baru `web/src/components/LabelPicker.jsx`.

### 1. Form buat label

- Input nama, pilihan warna (`<input type="color">`), tombol **Buat**.
- Pesan error "nama sudah dipakai" harus terlihat.

### 2. Pasang dan lepas

- Di tiap tugas ada tombol **Label** yang membuka daftar semua label dengan centang.
- Mencentang atau menghapus centang mengirim `PUT` berisi semua id yang tercentang.

### 3. Tampilkan

- Label tampil sebagai kotak kecil berwarna di bawah judul tugas.
- Teks di dalamnya harus terbaca, baik warnanya gelap maupun terang.

**Selama BE belum jadi:** pakai daftar label palsu.

---

## Cara tes

| Lakukan | Harus terjadi |
| --- | --- |
| Buat label `bug` dan `desain` | Muncul di daftar |
| Buat label `Bug` | Ditolak `409` |
| Pasang keduanya di tugas 2 | Dua kotak berwarna |
| Refresh | Masih ada |
| Lepas `desain` | Tinggal `bug` |
| Di `/docs`, `PUT` tugas 2 dengan `[1, 99]` | `400`, label lama tidak berubah |

## Sering salah

- Menghapus label lama sebelum memeriksa id baru.
- Mengira `PUT` menambah label, padahal mengganti.
