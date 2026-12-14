import { useEffect, useRef, useState } from 'react';
import { createTask, deleteTask, getProjects, getTasks, restoreTask, updateTask } from './api';
import FilterBar from './components/FilterBar';
import TaskForm from './components/TaskForm';
import TaskItem from './components/TaskItem';
import CsvPage from './components/CsvPage';
import Dashboard from './components/Dashboard';
import KanbanBoard from './components/KanbanBoard';
import TrashPage from './components/TrashPage';
import './App.css';

const MENU = ['Daftar', 'Dashboard', 'Kanban', 'Sampah', 'CSV'];

const FILTER_AWAL = {
  inputQ: '',
  q: '',
  project_id: '',
  sort: 'id',
  order: 'desc',
};

export default function App() {
  const [halaman, setHalaman] = useState('Daftar');
  const [projects, setProjects] = useState([]);
  const [tasks, setTasks] = useState([]);
  const [filter, setFilter] = useState(FILTER_AWAL);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [errorAksi, setErrorAksi] = useState(null);
  const [versi, setVersi] = useState(0);
  const [idDihapus, setIdDihapus] = useState(null);
  const timerUndoRef = useRef(null);

  useEffect(() => {
    getProjects()
      .then(setProjects)
      .catch((e) => setError(e.message));
  }, []);

  useEffect(() => {
    getTasks({
      q: filter.q,
      project_id: filter.project_id,
      sort: filter.sort,
      order: filter.order,
      limit: 100,
    })
      .then((data) => {
        setTasks(data);
        setError(null);
      })
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false));
  }, [filter.q, filter.project_id, filter.sort, filter.order, versi]);

  function ubahFilter(perubahan) {
    setFilter((prev) => ({ ...prev, ...perubahan }));
  }

  useEffect(() => {
    return () => {
      if (timerUndoRef.current) clearTimeout(timerUndoRef.current);
    };
  }, []);

  function muatUlang() {
    setVersi((v) => v + 1);
  }

  async function tambah(data) {
    await createTask(data);
    muatUlang();
  }

  async function ubahStatus(id, statusBaru) {
    setErrorAksi(null);
    try {
      await updateTask(id, { status: statusBaru });
      muatUlang();
    } catch (e) {
      setErrorAksi(e.message);
    }
  }

  function tampilkanUndo(id) {
    if (timerUndoRef.current) {
      clearTimeout(timerUndoRef.current);
      timerUndoRef.current = null;
    }
    setIdDihapus(id);
    timerUndoRef.current = setTimeout(() => {
      setIdDihapus(null);
      timerUndoRef.current = null;
    }, 5000);
  }

  async function hapus(id) {
    if (!window.confirm('Hapus tugas ini?')) return;
    setErrorAksi(null);
    try {
      await deleteTask(id);
      muatUlang();
      tampilkanUndo(id);
    } catch (e) {
      setErrorAksi(e.message);
    }
  }

  async function urungkan() {
    if (!idDihapus) return;
    if (timerUndoRef.current) {
      clearTimeout(timerUndoRef.current);
      timerUndoRef.current = null;
    }

    const id = idDihapus;
    setIdDihapus(null);

    try {
      await restoreTask(id);
      muatUlang();
    } catch (e) {
      setErrorAksi(e.message);
    }
  }

  function namaProject(id) {
    return projects.find((p) => p.id === id)?.name ?? `Project ${id}`;
  }

  const sisa = tasks.filter((t) => t.status !== 'done').length;

  return (
    <main className="halaman">
      <h1>Sakura Tasks</h1>
      <p className="subjudul">{sisa} tugas belum selesai</p>
      <nav className="menu">
        {MENU.map((m) => (
          <button key={m} className={m === halaman ? 'aktif' : ''} onClick={() => setHalaman(m)}>
            {m}
          </button>
        ))}
      </nav>
      {errorAksi && <p className="error">⚠ {errorAksi}</p>}
      {halaman === 'Daftar' && (
        <>
          <TaskForm projects={projects} onTambah={tambah} />
          <FilterBar projects={projects} filter={filter} onUbahFilter={ubahFilter} />
          {loading && <p className="info">Memuat tugas…</p>}
          {error && <p className="error">⚠ {error}</p>}
          {!loading && !error && tasks.length === 0 && <p className="info">Tidak ada tugas yang cocok</p>}
          {!loading && !error && tasks.length > 0 && (
            <ul className="daftar">
              {tasks.map((t) => (
                <TaskItem key={t.id} task={t} namaProject={namaProject(t.project_id)} onUbahStatus={ubahStatus} onHapus={hapus} />
              ))}
            </ul>
          )}
        </>
      )}
      {halaman === 'Dashboard' && <Dashboard projects={projects} />}
      {halaman === 'Kanban' && <KanbanBoard tasks={tasks} projects={projects} onBerubah={muatUlang} />}
      {halaman === 'Sampah' && <TrashPage projects={projects} versi={versi} onBerubah={muatUlang} />}
      {halaman === 'CSV' && <CsvPage onBerubah={muatUlang} />}

      {idDihapus !== null && (
        <div className="toast" role="status" aria-live="polite">
          <span>Tugas dihapus</span>
          <button type="button" onClick={urungkan}>
            Urungkan
          </button>
        </div>
      )}
    </main>
  );
}
