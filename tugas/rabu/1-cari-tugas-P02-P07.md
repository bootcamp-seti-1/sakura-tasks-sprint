# Cari Tugas

**Rabu** (mulai Selasa) · **BE: P02** · **FE: P07**

## Ceritanya

Dina, anggota tim, punya puluhan tugas dari tiga proyek. Untuk menemukan tugas "halaman daftar kue" ia harus membaca daftar dari atas. Ia ingin mengetik sebagian judul, memilih proyek, dan mengurutkan menurut tenggat.

## Keadaan sekarang

- `GET /v1/tasks` sudah bisa menyaring `status` dan `priority`.
- Belum bisa mencari judul, menyaring proyek, atau memilih urutan.
- Web menampilkan semua tugas tanpa kotak cari.

## Kesepakatan data

```text
GET /v1/tasks?q=halaman&project_id=1&sort=due_date&order=asc
```

Semua parameter boleh tidak diisi. Bentuk jawabannya **tidak berubah**: daftar tugas seperti sekarang.

---

## P02: Backend

File yang diubah: `api/routers/tasks.py`, fungsi `daftar_task`.

### 1. Cari judul (`q`)

Tambahkan parameter `q` yang boleh kosong. Kalau diisi, tampilkan tugas yang judulnya **mengandung** teks itu.

- Ikuti pola `status` yang sudah ada: tambah ke `syarat` dan `params`.
- Pakai `title LIKE %s`. Tanda `%` dirangkai di Python: `f"%{q}%"`.
- Jangan menempelkan `q` langsung ke teks SQL (rawan SQL injection).

### 2. Saring proyek (`project_id`)

Tambahkan parameter `project_id` bertipe angka. Proyek yang tidak ada cukup menghasilkan daftar kosong.

### 3. Urutkan (`sort` dan `order`)

| Parameter | Pilihan | Kalau kosong |
| --- | --- | --- |
| `sort` | `id`, `due_date`, `priority` | `id` |
| `order` | `asc`, `desc` | `asc` |

- Pakai `Literal[...]` supaya pilihan lain otomatis ditolak `422`.
- Nama kolom tidak bisa dikirim lewat `%s`, jadi hanya boleh dari pilihan tetap itu.
- Tugas tanpa tenggat harus di akhir. Petunjuk: `ORDER BY due_date IS NULL, due_date`.

---

## P07: Frontend

File yang diubah: `web/src/api.js`, `web/src/App.jsx`, dan file baru `web/src/components/FilterBar.jsx`.

### 1. Kotak cari

- Buat komponen `FilterBar` berisi satu input dan tombol **Cari**. Tombol Enter juga harus jalan (pakai `<form>`).
- Di `api.js`, tambahkan `q` ke `getTasks`. Parameter kosong jangan ikut dikirim.

### 2. Pilihan proyek

- Dropdown berisi "Semua proyek" dan daftar proyek. Data `projects` sudah ada di `App.jsx`.

### 3. Pilihan urutan

- Dropdown: "Terbaru dibuat" (`id`, `desc`), "Tenggat terdekat" (`due_date`, `asc`), "Prioritas tertinggi" (`priority`, `asc`).

**Petunjuk:** simpan semua filter dalam satu state di `App.jsx`, lalu masukkan state itu ke daftar dependensi `useEffect` yang memuat tugas.

Kalau tidak ada hasil, tampilkan "Tidak ada tugas yang cocok", bukan halaman kosong.

**Selama BE belum jadi:** tampilannya tetap bisa dibuat. Cek di F12 → Network apakah alamat yang terkirim sudah benar.

---

## Cara tes

| Lakukan | Harus terjadi |
| --- | --- |
| Cari `halaman` | Tugas 1, 2, 7 |
| Cari `KUE` | Hanya tugas 2 (huruf besar tidak berpengaruh) |
| Pilih Aplikasi Kasir | Tugas 4, 5, 8 |
| Aplikasi Kasir + cari `struk` | Hanya tugas 5 |
| Tenggat terdekat, semua proyek | Urutan 1, 2, 4, 6, 7, 8, 3, 5 |
| Cari `zzz` | Pesan "Tidak ada tugas yang cocok" |
| Di `/docs`, isi `sort=abc` | `422` |
| Kosongkan semua filter | 8 tugas tampil lagi |

## Sering salah

- `q` kosong ikut disaring sehingga hasilnya aneh. Cek dulu apakah diisi.
- Lupa menambah state filter ke `useEffect`, jadi daftar tidak berubah.
