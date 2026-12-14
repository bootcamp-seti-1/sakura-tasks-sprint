import { useEffect, useState } from "react";
import { getTrashTasks, restoreTask } from "../api";


export default function TrashPage({ projects, versi, onBerubah }) {
  const [tasks, setTasks] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [memulihkan, setMemulihkan] = useState(null);

  function muat() {
    setLoading(true);
    getTrashTasks()
      .then((data) => {
        setTasks(data);
        setError(null);
      })
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false));
  }

  useEffect(() => {
    muat();
  }, [versi]);

  async function pulihkan(id) {
    setMemulihkan(id);
    try {
      await restoreTask(id);
      onBerubah();
    } catch (e) {
      setError(e.message);
    } finally {
      setMemulihkan(null);
    }
  }

  function namaProject(id) {
    return projects.find((p) => p.id === id)?.name ?? `Project ${id}`;
  }

  return (
    <section>
      <h2>Tempat Sampah</h2>
      <p className="subjudul">Tugas yang dihapus masih bisa dipulihkan dari sini.</p>
      {loading && <p className="info">Memuat…</p>}
      {error && <p className="error">⚠ {error}</p>}
      {!loading && !error && tasks.length === 0 && (
        <p className="info">Tempat sampah kosong</p>
      )}

      {/* State: ada data */}
      {!loading && !error && tasks.length > 0 && (
        <ul className="daftar">
          {tasks.map((t) => (
            <li key={t.id} className="task task-sampah">
              <div className="task-info">
                <strong>{t.title}</strong>
                <small>
                  {namaProject(t.project_id)} · di tempat sampah
                </small>
              </div>
              <button
                type="button"
                onClick={() => pulihkan(t.id)}
                disabled={memulihkan === t.id}
              >
                {memulihkan === t.id ? "Memulihkan…" : "Pulihkan"}
              </button>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}