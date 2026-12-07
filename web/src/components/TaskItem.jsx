import { STATUS } from "../konstanta";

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
  return (
    <li className={`task task-${task.status}`}>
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
      <button className="hapus" onClick={() => onHapus(task.id)}>
        Hapus
      </button>
    </li>
  );
}
