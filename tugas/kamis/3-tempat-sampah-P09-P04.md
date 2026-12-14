# Tempat Sampah

**Kamis** · **BE: P09** · **FE: P04**

## Ceritanya

Admin salah klik **Hapus** pada "Laporan penjualan harian" dan datanya hilang selamanya. Tugas yang dihapus seharusnya masuk tempat sampah dan bisa dikembalikan.

## Keadaan sekarang

`DELETE` benar-benar membuang baris dari database.

## Kesepakatan data

| Alamat | Hasil |
| --- | --- |
| `DELETE /v1/tasks/5` | `204`, tugas ditandai terhapus |
| `GET /v1/tasks/sampah` | daftar tugas terhapus |
| `POST /v1/tasks/5/pulihkan` | tugas yang sudah kembali |

---

## P09: Backend

### 1. Hapus lunak

File baru: `db/migrations/004-hapus-lunak.sql`, menambah kolom `deleted_at TIMESTAMP NULL` ke `tasks`.

Ubah `hapus_task`: bukan `DELETE`, tetapi mengisi `deleted_at` dengan `NOW()`. Menghapus tugas yang sudah di sampah membalas `404`.

### 2. Sampah dan pulihkan

- `/sampah` ditulis **sebelum** `/{task_id}`. Kalau tidak, kata "sampah" dianggap id dan hasilnya `422`.
- Memulihkan tugas yang tidak ada di sampah membalas `404`.

### 3. Sembunyikan di semua tempat

Tambahkan syarat `deleted_at IS NULL` di:

- [ ] `daftar_task`
- [ ] `cari_task`
- [ ] tugas per proyek dan ringkasan (`routers/projects.py`)
- [ ] statistik buatan P05. Pada `LEFT JOIN`, taruh syaratnya di bagian `ON`, bukan `WHERE`
- [ ] ekspor CSV buatan P10

**Koordinasi:** P08 mencatat riwayat di `hapus_task`, jadi gabungkan dengan hati-hati.

---

## P04: Frontend

File: `api.js`, `App.jsx` (untuk Urungkan), dan `web/src/components/TrashPage.jsx` (sudah ada, menerima `projects`, `onBerubah`).

### 1. Halaman sampah

Tombol menu **Sampah** sudah tersedia. Tampilkan judul dan nama proyek. Kalau kosong: "Tempat sampah kosong".

### 2. Tombol Pulihkan

Setelah dipulihkan, tugas hilang dari sampah dan muncul di daftar.

### 3. Tombol Urungkan

- Setelah menghapus, muncul pemberitahuan "Tugas dihapus" dengan tombol **Urungkan** selama 5 detik.
- Urungkan memanggil endpoint pulihkan.
- Petunjuk: simpan id yang baru dihapus di state, dan pakai `setTimeout` untuk menghilangkannya. Batalkan timer lama dengan `clearTimeout` kalau ada penghapusan baru.

---

## Cara tes

| Lakukan | Harus terjadi |
| --- | --- |
| Hapus tugas 5 | Hilang dari daftar, muncul tombol Urungkan |
| Buka Sampah | Tugas 5 ada |
| Buka Dashboard | todo jadi 4 |
| Di `/docs`, `GET` tugas 5 | `404` |
| Pulihkan | Tugas 5 kembali |
| Hapus lagi, klik Urungkan | Langsung kembali |
| Hapus, tunggu 6 detik | Tombol Urungkan hilang |
