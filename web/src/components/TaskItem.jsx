import { useEffect, useState } from "react";
import { STATUS } from "../konstanta";
import { createLabel, getLabels, getTaskLabels, updateTaskLabels } from "../api";
import LabelPicker from "./LabelPicker";
import ActivityPanel from "./ActivityPanel";
import CommentPanel from "./CommentPanel";

function formatTanggal(iso) {
  if (!iso) return "tanpa tenggat";
  return new Date(iso).toLocaleDateString("id-ID", {
    day: "numeric", month: "short", year: "numeric", timeZone: "UTC",
  });
}

export default function TaskItem({ task, namaProject, onUbahStatus, onHapus }) {
  // State dari P08/P03 (Komentar & Riwayat)
  const [komentarTerbuka, setKomentarTerbuka] = useState(false);
  const [riwayatTerbuka, setRiwayatTerbuka] = useState(false);

  // State dari P09 (Label)
  const [semuaLabel, setSemuaLabel] = useState([]);
  const [labelTugas, setLabelTugas] = useState([]);

  useEffect(() => {
    getLabels().then(setSemuaLabel).catch(() => setSemuaLabel([]));
    getTaskLabels(task.id).then(setLabelTugas).catch(() => setLabelTugas([]));
  }, [task.id]);

  async function handleToggleLabel(labelIdsBaru) {
    const hasilTerbaru = await updateTaskLabels(task.id, labelIdsBaru);
    setLabelTugas(hasilTerbaru);
  }

  async function handleBuatLabel(dataLabel) {
    const labelBaru = await createLabel(dataLabel);
    setSemuaLabel((prev) => [...prev, labelBaru]);
  }

  return (
    <li className={`task task-${task.status}`}>
      <div className="task-row">
        <div className="task-info">
          <strong>{task.title}</strong>
          
          {/* Komponen Label Picker (P09) */}
          <LabelPicker
            semuaLabel={semuaLabel}
            labelTugas={labelTugas}
            onToggleLabel={handleToggleLabel}
            onBuatLabel={handleBuatLabel}
          />
          
          <small>
            {namaProject} · prioritas {task.priority} · {formatTanggal(task.due_date)}
          </small>
        </div>

        {/* Dropdown Status */}
        <select value={task.status} onChange={(e) => onUbahStatus(task.id, e.target.value)}>
          {STATUS.map((s) => (
            <option key={s} value={s}>{s}</option>
          ))}
        </select>

        {/* Tombol Komentar & Riwayat */}
        <button
          type="button"
          className="komentar-toggle"
          aria-expanded={komentarTerbuka}
          aria-controls={`komentar-${task.id}`}
          onClick={() => setKomentarTerbuka((terbuka) => !terbuka)}
        >
          {komentarTerbuka ? "Tutup komentar" : "Komentar"}
        </button>
        <button
          type="button"
          className="komentar-toggle"
          aria-expanded={riwayatTerbuka}
          aria-controls={`riwayat-${task.id}`}
          onClick={() => setRiwayatTerbuka((terbuka) => !terbuka)}
        >
          {riwayatTerbuka ? "Tutup riwayat" : "Riwayat"}
        </button>
        <button type="button" className="hapus" onClick={() => onHapus(task.id)}>
          Hapus
        </button>
      </div>

      {/* Panel Komentar & Riwayat */}
      {komentarTerbuka && <CommentPanel taskId={task.id} id={`komentar-${task.id}`} />}
      {riwayatTerbuka && <ActivityPanel taskId={task.id} id={`riwayat-${task.id}`} />}
    </li>
  );
}