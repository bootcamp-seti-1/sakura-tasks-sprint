-- Menambahkan kolom deleted_at bertipe TIMESTAMP NULL ke tabel tasks.
-- Dipakai TIMESTAMP NULL agar tugas aktif bernilai NULL dan tugas yang dihapus menyimpan waktu penghapusan;
-- tidak memakai NOT NULL dengan default waktu karena baris baru/aktif seharusnya belum berstatus terhapus.
ALTER TABLE tasks
  ADD COLUMN deleted_at TIMESTAMP NULL DEFAULT NULL;

-- Menambahkan indeks pada kolom deleted_at untuk mempercepat penyaringan tugas aktif (deleted_at IS NULL) dan daftar sampah.
-- Dipakai indeks karena query daftar tugas, pencarian, dan proyek akan sering menyaring berdasarkan deleted_at.
CREATE INDEX idx_tasks_deleted_at ON tasks (deleted_at); 