import { useEffect, useState } from "react";
import { getStatistik } from "../api";
import "../component/css/dashboard.css";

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

      <div className="dashboard-bento">
        <div className="v-stack dashboard-main">
          <div className="status-row">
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
            <h3 className="panel-title">Progres Proyek</h3>
            <div className="panel-list">
              {data.projects.map((p) => {
                const terlambatCount = data.terlambat.filter(
                  (item) => item.project_id === p.id
                ).length;
                const sisa = Math.max(0, p.total - p.selesai - terlambatCount);

                return (
                  <div key={p.id} className="progress-item">
                    <div className="progress-header">
                      <strong>{p.name}</strong>
                      <span>
                        {p.selesai} dari {p.total} ({p.persen}%)
                      </span>
                    </div>
                    <div className="progress-track">
                      <div
                        className="progress-fill"
                        style={{ width: `${p.persen}%` }}
                      />
                    </div>
                    <div className="cookie-row">
                      {Array.from({ length: p.selesai }, (_, i) => (
                        <span key={`done-${i}`} className="cookie-dot cookie-done" />
                      ))}
                      {Array.from({ length: terlambatCount }, (_, i) => (
                        <span key={`late-${i}`} className="cookie-dot cookie-late" />
                      ))}
                      {Array.from({ length: sisa }, (_, i) => (
                        <span key={`left-${i}`} className="cookie-dot cookie-left" />
                      ))}
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        </div>

        <div className="v-stack" id="d-late">
          <h3 className="panel-title">Tugas Terlambat</h3>
          <div className="panel-list">
            {data.terlambat.length === 0 ? (
              <p>Tidak ada tugas terlambat</p>
            ) : (
              data.terlambat.map((item) => (
                <div key={item.id} className="late-card">
                  <strong>{item.title}</strong>
                  <p className="late-project">{projectNames[item.project_id]}</p>
                  <span className="late-date">{item.due_date}</span>
                </div>
              ))
            )}
          </div>
        </div>
      </div>
    </div>
  );
}