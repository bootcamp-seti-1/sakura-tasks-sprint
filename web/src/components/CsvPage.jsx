import { useRef, useState } from "react";
import { URL_EKSPOR_CSV, imporTasks } from "../api";

export default function CsvPage({ onBerubah }) {
  const [file, setFile] = useState(null);
  const [pesan, setPesan] = useState("");
  const [error, setError] = useState("");
  const [kesalahan, setKesalahan] = useState([]);
  const [sedangUnggah, setSedangUnggah] = useState(false);
  const inputRef = useRef(null);

  async function handleUnggah(e) {
    e.preventDefault();
    setPesan("");
    setError("");
    setKesalahan([]);

    if (!file) {
      setPesan("Pilih file CSV terlebih dahulu.");
      return;
    }

    setSedangUnggah(true);
    try {
      const hasil = await imporTasks(file);

      if (!hasil.ok) {
        setKesalahan(hasil.kesalahan);
        return;
      }

      setPesan(`${hasil.diimpor} tugas diimpor`);
      setFile(null);
      if (inputRef.current) {
        inputRef.current.value = "";
      }

      if (onBerubah) {
        onBerubah();
      }
    } catch (err) {
      setError(err.message);
    } finally {
      setSedangUnggah(false);
    }
  }

  return (
    <div>
      <section className="form">
        <h2 className="lebar">Ekspor CSV</h2>
        <p className="info lebar">Unduh semua tugas dalam format CSV untuk laporan.</p>
        <div className="lebar">
          <a href={URL_EKSPOR_CSV} download="tasks.csv">
            <button type="button">Unduh CSV</button>
          </a>
        </div>
      </section>

      <form className="form" onSubmit={handleUnggah}>
        <h2 className="lebar">Impor CSV</h2>
        <input
          ref={inputRef}
          type="file"
          accept=".csv"
          onChange={(e) => setFile(e.target.files[0] || null)}
        />
        <button type="submit" disabled={sedangUnggah}>
          {sedangUnggah ? "Mengunggah..." : "Unggah"}
        </button>

        {pesan && <p className="info lebar">{pesan}</p>}
        {error && <p className="error lebar">⚠ {error}</p>}
      </form>

      {kesalahan.length > 0 && (
        <section className="form">
          <h2 className="lebar">Kesalahan Impor</h2>
          <table className="lebar" border="1" cellPadding="8" style={{ borderCollapse: "collapse", width: "100%" }}>
            <thead>
              <tr>
                <th>Baris</th>
                <th>Masalah</th>
              </tr>
            </thead>
            <tbody>
              {kesalahan.map((item, idx) => (
                <tr key={idx}>
                  <td>{item.baris}</td>
                  <td>{item.pesan}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </section>
      )}
    </div>
  );
}