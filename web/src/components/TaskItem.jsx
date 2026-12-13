import { useState } from "react";
import { STATUS } from "../konstanta";
import ActivityPanel from "./ActivityPanel";
import CommentPanel from "./CommentPanel";

function formatTanggal(iso) {
  if (!iso) return "tanpa tenggat";
  return new Date(iso).toLocaleDateString("id-ID", {
    day: "numeric",
    month: "short",
    year: "numeric",
    timeZone: "UTC",
  });
}

export default function TaskItem({ task, namaProject, onUbahStatus, onHapus }) {
  const [komentarTerbuka, setKomentarTerbuka] = useState(false);
  const [riwayatTerbuka, setRiwayatTerbuka] = useState(false);

  return (
    <li className={`task task-${task.status}`}>
      <div className="task-row">
        <div className="task-info">
          <strong>{task.title}</strong>
          <small>
            {namaProject} · prioritas {task.priority} · {formatTanggal(task.due_date)}
          </small>
        </div>
        <select value={task.status} onChange={(e) => onUbahStatus(task.id, e.target.value)}>
          {STATUS.map((s) => (
            <option key={s} value={s}>
              {s}
            </option>
          ))}
        </select>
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
      {komentarTerbuka && <CommentPanel taskId={task.id} id={`komentar-${task.id}`} />}
      {riwayatTerbuka && <ActivityPanel taskId={task.id} id={`riwayat-${task.id}`} />}
    </li>
  );
}
