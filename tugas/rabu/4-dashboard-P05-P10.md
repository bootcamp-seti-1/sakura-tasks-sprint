# Dashboard

**Rabu** (mulai Selasa) · **BE: P05** · **FE: P10**

## Ceritanya

Setiap pagi Mas Bayu bertanya: "Proyek mana yang paling tertinggal? Ada yang lewat tenggat?" Ia ingin satu halaman yang menjawabnya tanpa menghitung sendiri.

## Keadaan sekarang

Web hanya menampilkan jumlah tugas yang belum selesai.

## Kesepakatan data

`GET /v1/statistik`

```json
{
  "status": {"todo": 5, "doing": 2, "done": 1},
  "projects": [
    {"id": 1, "name": "Website Toko Kue", "total": 3, "selesai": 1, "persen": 33}
  ],
  "terlambat": [
    {"id": 2, "project_id": 1, "title": "Halaman daftar kue", "due_date": "2026-11-27"}
  ]
}
```

---

## P05: Backend

File baru: `api/routers/statistik.py`, daftarkan di `main.py`.

### 1. Jumlah per status

- Pakai `GROUP BY status`.
- Status yang jumlahnya nol tetap harus muncul dengan angka 0. Lihat cara `ringkasan_project` di `routers/projects.py`.

### 2. Progres per proyek

- Satu query untuk semua proyek, jangan satu query per proyek.
- Pakai `LEFT JOIN` supaya proyek tanpa tugas tetap muncul.
- `persen` dibulatkan. Proyek tanpa tugas bernilai 0, jangan sampai membagi dengan nol.
- Hasil `SUM` dari MySQL berupa `Decimal`. Ubah dengan `int()`.

### 3. Tugas terlambat

- Syarat: status bukan `done` **dan** `due_date` sebelum hari ini (`CURDATE()`).
- Urutkan dari yang paling lama terlambat.

---

## P10: Frontend

File: `web/src/api.js` dan `web/src/components/Dashboard.jsx` (sudah ada, masih kosong).

### 1. Kartu angka

- Tombol menu **Dashboard** sudah tersedia. Kamu tinggal mengisi komponennya.
- Tiga kartu: todo, doing, done.

### 2. Batang progres

- Satu baris per proyek: nama, batang, dan tulisan seperti "1 dari 3 (33%)".
- Batangnya cukup `<div>` dengan lebar sesuai persen.

### 3. Daftar terlambat

- Judul, nama proyek, dan tanggal tenggat.
- Kalau kosong: "Tidak ada tugas terlambat".

**Selama BE belum jadi:** simpan contoh JSON di atas sebagai data palsu.

---

## Cara tes

| Lakukan | Harus terjadi |
| --- | --- |
| Buka dashboard | todo 5, doing 2, done 1 |
| Lihat progres | Toko Kue 33%, dua proyek lain 0% |
| Lihat terlambat | Tugas 2, 4, 6 |
| Ubah tugas 2 jadi `done`, buka dashboard lagi | done 2, Toko Kue 67%, terlambat tinggal 4 dan 6 |

## Sering salah

- Dashboard tidak memuat ulang saat dibuka kembali.
- Persen tampil `33.3333`.
