import { useState } from "react";

export default function TaskForm({ projects, onTambah }) {
  const [title, setTitle] = useState("");
  const [projectId, setProjectId] = useState("");
  const [priority, setPriority] = useState("2");
  const [dueDate, setDueDate] = useState("");
  const [error, setError] = useState(null);
  const [mengirim, setMengirim] = useState(false);

  async function kirim(e) {
    e.preventDefault();
    setError(null);
    setMengirim(true);
    try {
      await onTambah({
        project_id: Number(projectId),
        title: title.trim(),
        priority: Number(priority),
        due_date: dueDate || null,
      });
      setTitle("");
      setDueDate("");
    } catch (err) {
      setError(err.message);
    } finally {
      setMengirim(false);
    }
  }

  return (
    <form className="form" onSubmit={kirim}>
      <h2 className="lebar">Tambah tugas</h2>
      <input
        className="lebar"
        value={title}
        onChange={(e) => setTitle(e.target.value)}
        placeholder="Judul tugas"
        required
      />
      <select value={projectId} onChange={(e) => setProjectId(e.target.value)} required>
        <option value="">Pilih project…</option>
        {projects.map((p) => (
          <option key={p.id} value={p.id}>
            {p.name}
          </option>
        ))}
      </select>
      <select value={priority} onChange={(e) => setPriority(e.target.value)}>
        <option value="1">Prioritas 1 (tinggi)</option>
        <option value="2">Prioritas 2</option>
        <option value="3">Prioritas 3 (rendah)</option>
      </select>
      <input type="date" value={dueDate} onChange={(e) => setDueDate(e.target.value)} />
      <button disabled={mengirim}>{mengirim ? "Menyimpan…" : "Tambah"}</button>
      {error && <p className="error lebar">⚠ {error}</p>}
    </form>
  );
}
