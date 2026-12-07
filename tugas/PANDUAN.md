# Panduan Sprint Sakura Tasks

Baca sekali di hari Selasa. Tugas harian ada di file terpisah.

## Aplikasinya

PT Sakura Soft mengerjakan beberapa proyek klien sekaligus. **Sakura Tasks** dipakai untuk mencatat tugas tiap proyek dan sampai mana pengerjaannya.

Sekarang sudah bisa: melihat daftar tugas, menambah, mengubah status, dan menghapus.

## Penggunanya

| Pengguna | Siapa | Butuh apa | Fitur yang membantu |
| --- | --- | --- | --- |
| Anggota tim | Programmer dan desainer yang mengerjakan tugas | Cepat menemukan tugasnya dan berdiskusi | Cari, Komentar, Label, Kanban |
| Ketua tim | Mas Bayu | Tahu proyek mana yang terlambat dan apa yang berubah | Dashboard, Riwayat |
| Admin | Yang mengurus data | Memindahkan data dari spreadsheet dan memulihkan yang salah hapus | CSV, Tempat sampah |

Aplikasi **belum punya login**. Ketiga pengguna ini membuka halaman yang sama.

## Jadwal

| Hari | Kegiatan |
| --- | --- |
| Selasa, 8 Des | 1 jam penjelasan, 1 jam menyiapkan laptop dan mulai tugas |
| Rabu, 9 Des | Menyelesaikan fitur pertama |
| Kamis, 10 Des | Tukar peran, fitur kedua |
| Senin, 14 Des | Presentasi |

## Peran

- **Product Owner (trainer):** menentukan tugas, menjawab pertanyaan, menerima atau menolak hasil.
- **Backend (BE):** database dan API.
- **Frontend (FE):** tampilan web.

Tiap orang sekali jadi BE dan sekali jadi FE.

## Cara tes

Sebelum tes, kembalikan data ke awal:

```bash
git switch main
git pull
bash db/reset.sh <user_mysql>
```

| Yang dites | Alatnya |
| --- | --- |
| BE | `http://localhost:8000/docs` (klik endpoint, **Try it out**, **Execute**) |
| FE | `http://localhost:5173`, dengan F12 untuk melihat error dan request |

Tes dilakukan **tiga kali**:

1. **Kamu sendiri**, sebelum buka PR.
2. **Pasanganmu**, saat mereview PR. Jalankan tabel "Cara tes", lalu tulis hasilnya di komentar PR.
3. **Trainer**, saat presentasi Senin.

Sebelum buka PR FE: `npm run lint` dan `npm run build` harus lulus.

## Cara mengirim pekerjaan

```bash
git switch main
git pull
git switch -c fitur/nama-fiturmu
# ... ngoding ...
git add .
git commit -m "feat(api): tambah pencarian tugas"
git push -u origin fitur/nama-fiturmu
```

Buka Pull Request di GitHub, pilih pasanganmu sebagai reviewer. Setelah disetujui: **Squash and merge**. Dilarang push langsung ke `main`.

## Presentasi Senin

Per pasangan, sekitar 10 menit untuk dua fitur:

1. Siapa penggunanya dan masalah apa yang diselesaikan.
2. Demo langsung dari `main`, mengikuti tabel "Cara tes".
3. Tiap orang menunjukkan satu potongan kodenya dan menjelaskannya.
4. Apa yang sulit dan apa yang belum selesai.
