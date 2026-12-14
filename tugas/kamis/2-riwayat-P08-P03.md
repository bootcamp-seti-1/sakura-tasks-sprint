# Riwayat Perubahan

**Kamis** · **BE: P08** · **FE: P03**

## Ceritanya

Tenggat "Cetak struk" tiba-tiba berubah dan tidak ada yang tahu kapan. Mas Bayu ingin tiap tugas menyimpan catatan: apa yang berubah, dari apa menjadi apa, dan kapan. Karena belum ada login, "siapa" belum dicatat.

## Keadaan sekarang

Perubahan langsung menimpa data lama, tanpa jejak.

## Kesepakatan data

`GET /v1/tasks/3/activities`, terbaru di atas:

```json
[
  {"id": 2, "action": "ubah", "changes": {"status": ["todo", "doing"]}, "created_at": "2026-12-10T09:10:00"},
  {"id": 1, "action": "buat", "changes": {}, "created_at": "2026-12-10T09:00:00"}
]
```

Isi `changes`: nama kolom, lalu `[lama, baru]`.

---

## P08: Backend

### 1. Tabel

File baru: `db/migrations/003-aktivitas.sql`

| Kolom | Tipe |
| --- | --- |
| `id` | angka, auto increment, kunci utama |
| `task_id` | angka, wajib |
| `action` | `VARCHAR(10)`, wajib |
| `changes` | `JSON` |
| `created_at` | `TIMESTAMP`, otomatis |

**Jangan** beri foreign key ke `tasks`, karena riwayat harus tetap ada setelah tugas dihapus. Daftar `DROP TABLE` di `schema.sql` sudah memuat `activities`.

### 2. Catat tiap perubahan

Buat satu fungsi `catat(task_id, action, changes)`, lalu panggil dari `buat_task`, `ubah_sebagian_task`, `ganti_task`, dan `hapus_task`.

- Catat **setelah** perubahannya berhasil.
- Permintaan yang ditolak tidak dicatat.

### 3. Nilai lama dan baru

- Ambil data lama dengan `cari_task` sebelum `UPDATE`.
- Hanya kolom yang nilainya benar-benar berbeda yang dicatat. Kalau tidak ada yang beda, tidak usah mencatat.
- Simpan dengan `json.dumps(changes, default=str)` (supaya tanggal bisa disimpan). Saat dibaca, ubah kembali dengan `json.loads`.
- Urutkan `ORDER BY id DESC`.

Endpoint riwayat **jangan** memakai `cari_task`, karena tugas terhapus harus tetap bisa dilihat riwayatnya.

**Koordinasi:** P07 (aturan status) dan P09 (hapus) mengubah fungsi yang sama.

---

## P03: Frontend

File: `api.js`, `TaskItem.jsx`, dan file baru `web/src/components/ActivityPanel.jsx`.

### 1. Tombol Riwayat

Membuka dan menutup panel di bawah tugas. Polanya sama dengan panel komentar.

### 2. Daftar perubahan

Waktu dalam format Indonesia, contohnya "10 Des 09.10". Ada keadaan memuat dan kosong.

### 3. Jadikan kalimat

| `action` | Tampilkan |
| --- | --- |
| `buat` | "Tugas dibuat" |
| `ubah` | "status: todo menjadi doing" (satu baris per kolom) |
| `hapus` | "Tugas dihapus" |

Nama kolom diterjemahkan: `title` → judul, `due_date` → tenggat, `priority` → prioritas. Nilai kosong ditulis "tidak ada".

---

## Cara tes

| Lakukan | Harus terjadi |
| --- | --- |
| Tambah tugas baru, buka riwayat | "Tugas dibuat" |
| Ubah statusnya ke doing | "status: todo menjadi doing" di paling atas |
| Pilih status yang sama lagi | Tidak ada catatan baru |
| Hapus tugas itu, `GET` riwayatnya di `/docs` | Catatan masih ada, termasuk `hapus` |
