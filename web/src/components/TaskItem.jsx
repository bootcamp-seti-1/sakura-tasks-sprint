// Mengimpor useEffect dan useState dari React.
// Dipakai useState untuk menampung data label yang bisa berubah, dan useEffect untuk memuat label saat komponen muncul;
// tidak memuat data langsung di badan fungsi komponen karena pemanggilan async di render akan memicu loop render ulang.
import { useEffect, useState } from "react";

// Mengimpor daftar konstanta STATUS dari modul konstanta.
// Dipakai agar daftar status ("todo", "doing", "done") terpusat; tidak mengetik ulang string status langsung di JSX agar tidak rawan typo.
import { STATUS } from "../konstanta";

// Mengimpor fungsi API label dari api.js.
// Dipakai agar akses data/mock label terpisah dari tampilan JSX; tidak menulis fetch() atau localStorage langsung di dalam TaskItem.jsx.
import { createLabel, getLabels, getTaskLabels, updateTaskLabels } from "../api";

// Mengimpor komponen anak LabelPicker.
// Dipakai agar logika kotak label, daftar centang, dan form buat label terbungkus rapi; tidak menumpuk semuanya di TaskItem.jsx agar mudah dibaca dan dirawat.
import LabelPicker from "./LabelPicker";

// Mengubah tanggal ISO menjadi format tanggal Indonesia ("id-ID").
// Dipakai agar tanggal mudah dibaca pengguna; tidak membiarkan string ISO mentah seperti "2026-11-20" tampil langsung.
function formatTanggal(iso) {
  // Mengembalikan teks "tanpa tenggat" jika tanggal kosong/null agar tidak menampilkan "Invalid Date".
  if (!iso) return "tanpa tenggat";

  // Memakai timeZone: "UTC" agar tanggal tidak mundur satu hari akibat perbedaan zona waktu lokal browser.
  return new Date(iso).toLocaleDateString("id-ID", {
    day: "numeric",
    month: "short",
    year: "numeric",
    timeZone: "UTC",
  });
}

// Komponen TaskItem untuk merender satu baris tugas beserta kontrol status, hapus, dan label.
export default function TaskItem({ task, namaProject, onUbahStatus, onHapus }) {
  // Menyimpan daftar semua label yang tersedia untuk ditampilkan di daftar centang LabelPicker.
  const [semuaLabel, setSemuaLabel] = useState([]);

  // Menyimpan daftar label yang menempel pada tugas ini saja agar badge di bawah judul khusus milik tugas terkait.
  const [labelTugas, setLabelTugas] = useState([]);

  // Memuat semua label dan label milik tugas ini ketika komponen muncul atau task.id berubah.
  // Dependency [task.id] dipakai agar data label mengikuti tugas yang dirender; tidak memakai [] kosong saja jika task.id bisa berganti.
  useEffect(() => {
    // Memakai .catch(() => []) agar bila endpoint/mock gagal, state tetap berupa array kosong dan tidak memicu unhandled rejection.
    getLabels()
      .then(setSemuaLabel)
      .catch(() => setSemuaLabel([]));

    getTaskLabels(task.id)
      .then(setLabelTugas)
      .catch(() => setLabelTugas([]));
  }, [task.id]);

  // Mengirim daftar ID label tercentang terbaru untuk mengganti label tugas (sesuai perilaku PUT).
  // Dipakai async/await agar alur menunggu hasil updateTaskLabels lalu langsung memperbarui state labelTugas.
  async function handleToggleLabel(labelIdsBaru) {
    const hasilTerbaru = await updateTaskLabels(task.id, labelIdsBaru);
    setLabelTugas(hasilTerbaru);
  }

  // Membuat label baru dan menambahkannya ke daftar semuaLabel.
  // Dipakai spread [...prev, labelBaru] agar array lama tidak dimutasi secara langsung (menjaga immutability state React).
  async function handleBuatLabel(dataLabel) {
    const labelBaru = await createLabel(dataLabel);
    setSemuaLabel((prev) => [...prev, labelBaru]);
  }

  return (
    // Class dinamis berdasarkan status tugas dipakai untuk styling per status di CSS.
    <li className={`task task-${task.status}`}>
      <div className="task-info">
        {/* Judul tugas dicetak tebal. */}
        <strong>{task.title}</strong>

        {/* LabelPicker ditempatkan tepat di bawah judul tugas sesuai ketentuan P09 agar kotak label tampil di bawah judul. */}
        <LabelPicker
          semuaLabel={semuaLabel}
          labelTugas={labelTugas}
          onToggleLabel={handleToggleLabel}
          onBuatLabel={handleBuatLabel}
        />

        {/* Informasi pendukung tugas (project, prioritas, tenggat). */}
        <small>
          {namaProject} · prioritas {task.priority} · {formatTanggal(task.due_date)}
        </small>
      </div>

      {/* Dropdown terkontrol: nilai mengikuti task.status dan memicu onUbahStatus saat diganti. */}
      <select value={task.status} onChange={(e) => onUbahStatus(task.id, e.target.value)}>
        {STATUS.map((s) => (
          // Dipakai key={s} karena nilai status unik; tidak memakai index agar identitas opsi konsisten.
          <option key={s} value={s}>
            {s}
          </option>
        ))}
      </select>

      {/* Tombol hapus memanggil callback onHapus dengan task.id. */}
      <button className="hapus" onClick={() => onHapus(task.id)}>
        Hapus
      </button>
    </li>
  );
}  