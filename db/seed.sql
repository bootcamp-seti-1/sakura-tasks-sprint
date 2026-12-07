INSERT INTO projects (id, name, client) VALUES
  (1, 'Website Toko Kue', 'Toko Kue Bu Sari'),
  (2, 'Aplikasi Kasir', 'Warung Pak Darto'),
  (3, 'Sistem Absensi', 'SD Harapan');

INSERT INTO tasks (id, project_id, title, status, priority, due_date) VALUES
  (1, 1, 'Desain halaman utama', 'done', 1, '2026-11-20'),
  (2, 1, 'Halaman daftar kue', 'doing', 1, '2026-11-27'),
  (3, 1, 'Form pemesanan', 'todo', 2, NULL),
  (4, 2, 'Hitung kembalian', 'todo', 1, '2026-11-30'),
  (5, 2, 'Cetak struk', 'todo', 3, NULL),
  (6, 3, 'Rancang tabel absensi', 'doing', 2, '2026-12-04'),
  (7, 3, 'Halaman rekap bulanan', 'todo', 2, '2026-12-18'),
  (8, 2, 'Laporan penjualan harian', 'todo', 3, '2026-12-20');
