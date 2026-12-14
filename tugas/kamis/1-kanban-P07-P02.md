# Papan Kanban

**Kamis** · **BE: P07** · **FE: P02**

## Ceritanya

Tim ingin melihat sekilas mana yang belum dikerjakan, sedang dikerjakan, dan selesai. Mereka ingin menggeser kartu. Tim juga sepakat: tugas tidak boleh langsung "selesai" tanpa pernah dikerjakan, dan satu proyek maksimal mengerjakan 3 tugas sekaligus.

## Keadaan sekarang

Status diubah lewat dropdown, dan boleh melompat ke mana saja.

## Kesepakatan data

```text
PATCH /v1/tasks/3
{"status": "doing"}
```

Kalau melanggar aturan, jawabannya `409`:

```json
{"detail": "Tugas todo harus dikerjakan dulu sebelum done"}
```

---

## P07: Backend

File: `api/routers/tasks.py`.

### 1. Urutan status

| Dari | Boleh ke |
| --- | --- |
| `todo` | `doing` |
| `doing` | `done` atau `todo` |
| `done` | `doing` |

- Buat satu fungsi pemeriksa, supaya bisa dipakai `PATCH` dan `PUT`.
- `cari_task` sudah memberi status yang lama.
- Status yang sama (tidak berubah) tidak boleh dianggap melanggar.

### 2. Batas 3 tugas doing per proyek

- Sebelum mengubah menjadi `doing`, hitung tugas `doing` di proyek itu, **tanpa** menghitung tugas yang sedang diubah.
- Kalau sudah 3, balas `409`.
- Perhatikan kasus tugas `doing` yang dipindah ke proyek lain.

### 3. Berlaku juga di PUT

Panggil fungsi yang sama dari `ganti_task`.

**Koordinasi:** P08 dan P09 juga mengubah file ini hari ini. Merge lebih awal.

---

## P02: Frontend

File: `web/src/components/KanbanBoard.jsx` (sudah ada, menerima `tasks`, `projects`, `onBerubah`).

### 1. Tiga kolom

- Tombol menu **Kanban** sudah tersedia.
- Tiap kolom punya judul dan jumlah kartunya. Kartu menampilkan judul, nama proyek, dan tenggat.

### 2. Geser kartu

Pakai drag and drop bawaan HTML:

| Bagian | Yang dipasang |
| --- | --- |
| Kartu | `draggable`, `onDragStart` menyimpan id lewat `e.dataTransfer.setData` |
| Kolom | `onDragOver` memanggil `e.preventDefault()`, `onDrop` membaca id |

Setelah dilepas, panggil `updateTask` yang sudah ada, lalu muat ulang.

### 3. Saat ditolak

- Kartu tetap di kolom asal.
- Tampilkan pesan dari API di atas papan.

---

## Cara tes (berurutan, mulai dari data awal)

| Lakukan | Harus terjadi |
| --- | --- |
| Geser tugas 3 dari todo ke done | Ditolak, ada pesan |
| Geser tugas 3 ke doing | Berhasil |
| Geser tugas 1 dari done ke doing | Berhasil, proyek Toko Kue punya 3 doing |
| Tambah tugas baru di Toko Kue, geser ke doing | Ditolak, batas 3 |
| Geser tugas 4 (proyek lain) ke doing | Berhasil |
| Refresh | Posisi kartu tetap |

## Sering salah

- Lupa `preventDefault()` di `onDragOver`, sehingga kartu tidak bisa dilepas.
- Id dari `dataTransfer` berupa teks, ubah dengan `Number()`.
