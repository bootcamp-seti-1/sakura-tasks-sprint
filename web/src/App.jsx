import { useEffect, useState } from "react";
import { createTask, deleteTask, getProjects, getTasks, updateTask } from "./api";
import TaskForm from "./components/TaskForm";
import TaskItem from "./components/TaskItem";
import CsvPage from "./components/CsvPage";
import Dashboard from "./components/Dashboard";
import KanbanBoard from "./components/KanbanBoard";
import TrashPage from "./components/TrashPage";
import "./App.css";

const MENU = ["Daftar", "Dashboard", "Kanban", "Sampah", "CSV"];

export default function App() {
  const [halaman, setHalaman] = useState("Daftar");
  const [projects, setProjects] = useState([]);
  const [tasks, setTasks] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [errorAksi, setErrorAksi] = useState(null);
  const [versi, setVersi] = useState(0);

  useEffect(() => {
    getProjects()
      .then(setProjects)
      .catch((e) => setError(e.message));
  }, []);

  useEffect(() => {
    getTasks({ limit: 100 })
      .then((data) => {
        setTasks(data);
        setError(null);
      })
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false));
  }, [versi]);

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

  async function hapus(id) {
    if (!window.confirm("Hapus tugas ini?")) return;
    setErrorAksi(null);
    try {
      await deleteTask(id);
      muatUlang();
    } catch (e) {
      setErrorAksi(e.message);
    }
  }

  function namaProject(id) {
    return projects.find((p) => p.id === id)?.name ?? `Project ${id}`;
  }

  const sisa = tasks.filter((t) => t.status !== "done").length;

  return (
    <main className="halaman">
      <h1>Sakura Tasks</h1>
      <p className="subjudul">{sisa} tugas belum selesai</p>
      <nav className="menu">
        {MENU.map((m) => (
          <button key={m} className={m === halaman ? "aktif" : ""} onClick={() => setHalaman(m)}>
            {m}
          </button>
        ))}
      </nav>
      {halaman === "Daftar" && (
        <>
          <TaskForm projects={projects} onTambah={tambah} />
          {errorAksi && <p className="error">⚠ {errorAksi}</p>}
          {loading && <p className="info">Memuat tugas…</p>}
          {error && <p className="error">⚠ {error}</p>}
          {!loading && !error && (
            <ul className="daftar">
              {tasks.map((t) => (
                <TaskItem
                  key={t.id}
                  task={t}
                  namaProject={namaProject(t.project_id)}
                  onUbahStatus={ubahStatus}
                  onHapus={hapus}
                />
              ))}
            </ul>
          )}
        </>
      )}
      {halaman === "Dashboard" && <Dashboard projects={projects} />}
      {halaman === "Kanban" && (
        <KanbanBoard tasks={tasks} projects={projects} onBerubah={muatUlang} />
      )}
      {halaman === "Sampah" && <TrashPage projects={projects} onBerubah={muatUlang} />}
      {halaman === "CSV" && <CsvPage onBerubah={muatUlang} />}
    </main>
  );
}
