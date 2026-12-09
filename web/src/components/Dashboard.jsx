import { useEffect, useState } from "react";
import { getStatistik } from "../api";
import "../component/css/dashboard.css";

const CARDS = [
  { key: "todo", label: "Todo", id: "d-todo" },
  { key: "doing", label: "Doing", id: "d-doing" },
  { key: "done", label: "Done", id: "d-done" },
];

export default function Dashboard() {
  const [data, setData] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    getStatistik()
      .then((res) => setData(res))
      .catch((err) => setError(err.message));
  }, []);

  if (error) {
    return <p>{error}</p>;
  }

  if (!data) {
    return <p>Memuat...</p>;
  }

const projectNames = {};
  for (const p of data.projects) {
    projectNames[p.id] = p.name;
  }

  return (
    <div>
      <h2>Dashboard</h2>

      <div className="h-stack">
        <div className="v-stack h3">
          <div className="d-card" id="d-todo">
            <strong>Todo</strong>
            <p>{data.status.todo}</p>
          </div>
          <div className="d-card" id="d-doing">
            <strong>Doing</strong>
            <p>{data.status.doing}</p>
          </div>
          <div className="d-card" id="d-done">
            <strong>Done</strong>
            <p>{data.status.done}</p>
          </div>
        </div>
        
        <div className="v-stack h-6" id="d-progress">
          {data.projects.map((p) => (
            <div key={p.id}>
              <div>
                <span>{p.name} - {p.selesai} dari {p.total} ({p.persen}%)</span>
              </div>
              <div style={{ background: "#e5e7eb", height: "10px", width: "200px" }}>
                <div
                  style={{
                    background: "#2563eb",
                    height: "100%",
                    width: `${p.persen}%`,
                  }}
                />
              </div>
            </div>

          ))
          }
        </div>
        
        <div className="v-stack h3" id="d-late">
          {data.terlambat.length === 0 ? (
            <p>Tidak ada tugas terlambat</p>
          ) : (
            data.terlambat.map((item) => (
              <div key={item.id} className="d-card">
                <strong>{item.id}</strong>
                <p>{projectNames[item.project_id]}</p>
                <span>{item.due_date}</span>
              </div>
            ))
          )}
        </div>
      </div>
    </div>
  )
}
