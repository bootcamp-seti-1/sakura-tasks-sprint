import { useState } from 'react';
import { updateTask } from '../api';
import './KanbanBoard.css';

const COLUMNS = [
  { status: 'todo', title: 'Belum dikerjakan' },
  { status: 'doing', title: 'Sedang dikerjakan' },
  { status: 'done', title: 'Selesai' },
];

export default function KanbanBoard({ tasks, projects, onBerubah }) {
  const [error, setError] = useState(null);

  function mulaiSeret(event, taskId) {
    event.dataTransfer.setData('text/plain', String(taskId));
    event.dataTransfer.effectAllowed = 'move';
  }

  async function lepasKartu(event, statusBaru) {
    const taskId = Number(event.dataTransfer.getData('text/plain'));
    const task = tasks.find((item) => item.id === taskId);

    if (!task || task.status === statusBaru) return;

    setError(null);

    try {
      await updateTask(taskId, { status: statusBaru });
      onBerubah();
    } catch (e) {
      setError(e.message);
    }
  }

  return (
    <>
      {error && <p className="error">⚠ {error}</p>}

      <div className="kanban-board">
        {COLUMNS.map((column) => {
          const tasksInColumn = tasks.filter((task) => task.status === column.status);

          return (
            <section className="kanban-column" key={column.status} onDragOver={(event) => event.preventDefault()} onDrop={(event) => lepasKartu(event, column.status)}>
              <header className="kanban-column-header">
                <h2>{column.title}</h2>
                <span className="badge">{tasksInColumn.length}</span>
              </header>

              <div className="kanban-cards">
                {tasksInColumn.map((task) => {
                  const project = projects.find((item) => item.id === task.project_id);

                  return (
                    <article className="kanban-card" key={task.id} draggable onDragStart={(event) => mulaiSeret(event, task.id)}>
                      <strong>{task.title}</strong>
                      <small>
                        {project?.name ?? `Project ${task.project_id}`} · {task.due_date ?? 'tanpa tenggat'}
                      </small>
                    </article>
                  );
                })}
              </div>
            </section>
          );
        })}
      </div>
    </>
  );
}

// 1. Buat tiga kolom
// 2. Buat tampilan kartu tugas
// 3. Jadikan kartu bisa diseret
// 4. Minta backend mengubah status
// 5. Tampilkan kalau perpindahan ditolak
