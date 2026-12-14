import { useEffect, useState } from "react";
import { getActivities } from "../api";

const formatWaktu = (waktu) => {
  const tanggal = new Date(waktu);
  const tanggalLokal = tanggal.toLocaleDateString("id-ID", {
    day: "numeric",
    month: "short",
  });
  const waktuLokal = tanggal.toLocaleTimeString("id-ID", {
    hour: "2-digit",
    minute: "2-digit",
    hourCycle: "h23",
  });
  return `${tanggalLokal} ${waktuLokal}`;
};

const tampilkanNilai = (nilai) => {
  return nilai === null || nilai === "" ? "tidak ada" : String(nilai);
};

const kalimatAktivitas = (aktivitas) => {
  if (aktivitas.action === "buat") {
    return ["Tugas dibuat"];
  }
  if (aktivitas.action === "hapus") {
    return ["Tugas dihapus"];
  }
  if (aktivitas.action === "ubah") {
    const namaKolom = {
      title: "judul",
      due_date: "tenggat",
      priority: "prioritas",
    };
    return Object.entries(aktivitas.changes ?? {}).map(([kolom, nilai]) => {
      const [lama, baru] = Array.isArray(nilai) ? nilai : [];
      return `${namaKolom[kolom] ?? kolom}: ${tampilkanNilai(lama)} menjadi ${tampilkanNilai(baru)}`;
    });
  }
  return [aktivitas.action];
};

export default function ActivityPanel({ taskId, id }) {
  const [activities, setActivities] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    let masihTerpasang = true;

    getActivities(taskId)
      .then((data) => {
        if (masihTerpasang) {
          setActivities(data);
          setError(null);
        }
      })
      .catch((e) => {
        if (masihTerpasang) {
          setError(e.message);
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

  return (
    <section className="komentar-panel" id={id} aria-label="Riwayat perubahan tugas">
      <h3>Riwayat perubahan</h3>
      {loading && <p className="info">Memuat riwayat…</p>}
      {!loading && !error && activities.length === 0 && (
        <p className="info">Belum ada riwayat</p>
      )}
      {!loading && activities.length > 0 && (
        <ul className="komentar-list">
          {activities.map((activity) => (
            <li key={activity.id} className="komentar">
              <div className="komentar-header">
                <div>
                  {kalimatAktivitas(activity).map((kalimat, index) => (
                    <div key={`${activity.id}-${index}`}>{kalimat}</div>
                  ))}
                </div>
                <time dateTime={activity.created_at}>{formatWaktu(activity.created_at)}</time>
              </div>
            </li>
          ))}
        </ul>
      )}
      {error && <p className="error">⚠ {error}</p>}
    </section>
  );
}
