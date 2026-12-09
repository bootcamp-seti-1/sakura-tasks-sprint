import { useEffect, useState } from "react";
import { createComment, getComments } from "../api";

const CONTOH_KOMENTAR = [
  {
    id: -1,
    task_id: 4,
    author: "Raka",
    body: "Pembulatan ke ratusan terdekat?",
    created_at: "2026-12-09T09:00:00",
  },
  {
    id: -2,
    task_id: 4,
    author: "Dina",
    body: "Gunakan Math.round(total / 100) * 100 untuk pembulatannya.",
    created_at: "2026-12-09T09:05:00",
  },
];

const KUNCI_KOMENTAR_DUMMY = "sakura-tasks-komentar-dummy";

function bacaKomentarDummy(taskId) {
  const tersimpan = window.localStorage.getItem(KUNCI_KOMENTAR_DUMMY);
  const semuaKomentar = tersimpan ? JSON.parse(tersimpan) : {};
  const komentarTugas = semuaKomentar[taskId];

  if (komentarTugas !== undefined) {
    if (!Array.isArray(komentarTugas)) {
      throw new Error("Data komentar dummy tidak valid.");
    }
    return komentarTugas;
  }

  return CONTOH_KOMENTAR.filter((comment) => comment.task_id === taskId);
}

function simpanKomentarDummy(taskId, comments) {
  const tersimpan = window.localStorage.getItem(KUNCI_KOMENTAR_DUMMY);
  const semuaKomentar = tersimpan ? JSON.parse(tersimpan) : {};
  semuaKomentar[taskId] = comments;
  window.localStorage.setItem(KUNCI_KOMENTAR_DUMMY, JSON.stringify(semuaKomentar));
}

function formatWaktu(waktu) {
  return new Date(waktu).toLocaleString("id-ID");
}

function formatPesanError(error) {
  return error.status ? `${error.status}: ${error.message}` : error.message;
}

export default function CommentPanel({ taskId, id }) {
  const [comments, setComments] = useState([]);
  const [author, setAuthor] = useState("");
  const [body, setBody] = useState("");
  const [loading, setLoading] = useState(true);
  const [loaded, setLoaded] = useState(false);
  const [mockMode, setMockMode] = useState(false);
  const [sending, setSending] = useState(false);
  const [taskTidakDitemukan, setTaskTidakDitemukan] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    let masihTerpasang = true;

    getComments(taskId)
      .then((data) => {
        if (masihTerpasang) {
          setComments(data);
          setLoaded(true);
          setMockMode(false);
          setTaskTidakDitemukan(false);
          setError(null);
        }
      })
      .catch((e) => {
        if (masihTerpasang) {
          if (e.status !== undefined && !(e.status === 404 && e.message === "Not Found")) {
            setComments([]);
            setLoaded(false);
            setMockMode(false);
            setTaskTidakDitemukan(e.status === 404);
            setError(formatPesanError(e));
            return;
          }

          try {
            setComments(bacaKomentarDummy(taskId));
            setLoaded(true);
            setMockMode(true);
            setTaskTidakDitemukan(false);
            setError(null);
          } catch (errorDummy) {
            setError(`Gagal memuat komentar dummy: ${errorDummy.message}`);
          }
        }
      })
      .finally(() => {
        if (masihTerpasang) {
          setLoading(false);
        }
      });

    return () => {
      masihTerpasang = false;
    };
  }, [taskId]);

  async function kirim(e) {
    e.preventDefault();
    setError(null);

    const data = { author: author.trim(), body: body.trim() };
    if (!data.author || !data.body) {
      setError("Nama dan isi komentar wajib diisi.");
      return;
    }

    setSending(true);

    try {
      if (mockMode) {
        const komentarBaru = {
          id: Date.now(),
          task_id: taskId,
          ...data,
          created_at: new Date().toISOString(),
        };
        const komentarTerbaru = [...comments, komentarBaru];
        simpanKomentarDummy(taskId, komentarTerbaru);
        setComments(komentarTerbaru);
      } else {
        const komentarBaru = await createComment(taskId, data);
        try {
          setComments(await getComments(taskId));
        } catch (e) {
          setComments((sebelumnya) => [...sebelumnya, komentarBaru]);
          setError(formatPesanError(e));
        }
      }
      setBody("");
    } catch (e) {
      setError(
        mockMode
          ? `Gagal menyimpan komentar dummy: ${e.message}`
          : formatPesanError(e),
      );
    } finally {
      setSending(false);
    }
  }

  return (
    <section className="komentar-panel" id={id} aria-label="Komentar tugas">
      <h3>Komentar</h3>
      {loading && <p className="info">Memuat…</p>}
      {mockMode && (
        <p className="info">Mode dummy aktif; komentar hanya tersimpan di browser ini.</p>
      )}
      {!loading && loaded && !mockMode && comments.length === 0 && (
        <p className="info">Belum ada komentar</p>
      )}
      {!loading && loaded && comments.length > 0 && (
        <ul className="komentar-list">
          {comments.map((comment) => (
            <li key={comment.id} className="komentar">
              <div className="komentar-header">
                <strong>{comment.author}</strong>
                <time dateTime={comment.created_at}>{formatWaktu(comment.created_at)}</time>
              </div>
              <p>{comment.body}</p>
            </li>
          ))}
        </ul>
      )}
      {error && <p className="error">⚠ {error}</p>}
      {!taskTidakDitemukan && (
        <form className="komentar-form" onSubmit={kirim}>
          <input
            value={author}
            onChange={(e) => setAuthor(e.target.value)}
            placeholder="Nama"
            aria-label="Nama"
            maxLength={50}
            required
          />
          <textarea
            value={body}
            onChange={(e) => setBody(e.target.value)}
            placeholder="Tulis komentar…"
            aria-label="Isi komentar"
            maxLength={500}
            required
          />
          <button type="submit" disabled={sending || loading}>
            {sending ? "Mengirim…" : "Kirim"}
          </button>
        </form>
      )}
    </section>
  );
}
