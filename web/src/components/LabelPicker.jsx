// Mengimpor useState dari React untuk mengelola state lokal komponen (buka/tutup panel, input form, error, dan status kirim).
// Dipilih useState dibanding variabel biasa di luar fungsi agar perubahan nilai memicu render ulang UI di React.
import { useState } from "react";

// Menentukan warna teks (gelap atau terang) secara otomatis dari kode warna latar #RRGGBB.
// Dipakai rumus luminansi berbasis bobot warna RGB agar teks label tetap terbaca baik di warna terang maupun gelap;
// tidak memakai warna teks statis (misalnya selalu putih) karena teks putih sulit dibaca pada warna kuning/pastel terang.
function warnaTeksKontras(hex) {
  // Jika format warna tidak valid atau kosong, gunakan teks putih sebagai pengaman agar fungsi tidak menghasilkan NaN.
  if (!hex || !hex.startsWith("#") || hex.length < 7) return "#ffffff";

  // Mengurai komponen R, G, dan B dari hex (#RRGGBB) ke bilangan desimal (0-255).
  // Dipakai parseInt berbasis 16 karena format warna hex menggunakan sistem bilangan heksadesimal.
  const r = parseInt(hex.slice(1, 3), 16);
  const g = parseInt(hex.slice(3, 5), 16);
  const b = parseInt(hex.slice(5, 7), 16);

  // Menghitung kecerahan visual dengan bobot (299, 587, 114) / 1000.
  // Dipilih bobot ini karena mata manusia paling sensitif terhadap hijau, lalu merah, lalu biru;
  // tidak memakai rata-rata polos (r + g + b) / 3 karena kurang akurat secara persepsi visual.
  const kecerahan = (r * 299 + g * 587 + b * 114) / 1000;

  // Memilih teks gelap (#1f2937) bila kecerahan > 140 dan teks terang (#ffffff) bila lebih gelap.
  // Ambang 140 dipilih sebagai titik tengah praktis agar warna terang tampak jelas dan warna gelap kontras.
  return kecerahan > 140 ? "#1f2937" : "#ffffff";
}

// Komponen LabelPicker menerima daftar semua label, label pada tugas saat ini, serta handler toggle & buat label.
export default function LabelPicker({
  semuaLabel,
  labelTugas,
  onToggleLabel,
  onBuatLabel,
}) {
  // State 'terbuka' mengatur tampil/sembunyinya daftar centang dan form buat label pada tugas ini.
  // Dibuat false di awal agar daftar tugas tetap ringkas; tidak selalu dibuka agar layar tidak penuh oleh form/checkbox di setiap tugas.
  const [terbuka, setTerbuka] = useState(false);

  // State 'namaBaru' untuk controlled input nama label.
  // Dipakai controlled input agar nilai input selalu sinkron dengan state React; tidak memakai uncontrolled ref agar mudah di-reset dan divalidasi.
  const [namaBaru, setNamaBaru] = useState("");

  // State 'warnaBaru' untuk nilai <input type="color">, diawali "#C2406B" sesuai contoh kesepakatan data.
  // Tidak memakai input teks manual untuk warna agar pengguna memilih format #RRGGBB yang valid dengan mudah.
  const [warnaBaru, setWarnaBaru] = useState("#C2406B");

  // State 'errorBuat' khusus menampung pesan error pembuatan label (seperti "nama sudah dipakai").
  // Dipisahkan dari state global halaman agar error saat membuat label tidak menimpa error utama daftar tugas.
  const [errorBuat, setErrorBuat] = useState(null);

  // State 'sedangKirim' menandai proses async sedang berjalan.
  // Dipakai untuk mencegah klik/submit ganda beruntun yang bisa menyebabkan request PUT/POST tumpang tindih.
  const [sedangKirim, setSedangKirim] = useState(false);

  // Membungkus ID label yang terpasang ke dalam Set.
  // Dipakai Set karena pengecekan .has(id) ringkas dan jelas; tidak mengubah array labelTugas secara langsung (immutability).
  const idTerpasang = new Set(labelTugas.map((l) => l.id));

  // Menangani perubahan centang pada salah satu label.
  async function handleCentang(labelId) {
    // Menghentikan eksekusi jika sedang ada proses kirim yang belum selesai.
    if (sedangKirim) return;

    setSedangKirim(true);
    try {
      // Menyusun array baru berisi seluruh ID label yang tercentang setelah perubahan ini.
      // Dipakai pola .filter() / spread [...] agar membuat array baru (tidak memutasi array lama);
      // dikirim sebagai seluruh daftar ID karena endpoint PUT mengganti seluruh label tugas, bukan sekadar menambah satu per satu.
      const idsBaru = idTerpasang.has(labelId)
        ? [...idTerpasang].filter((id) => id !== labelId)
        : [...idTerpasang, labelId];

      await onToggleLabel(idsBaru);
    } finally {
      // Selalu mengembalikan status 'sedangKirim' ke false meski terjadi error agar kontrol tidak terkunci.
      setSedangKirim(false);
    }
  }

  // Menangani pengiriman form pembuatan label baru.
  async function handleBuat(e) {
    // Mencegah reload halaman bawaan form HTML agar state React tidak hilang.
    e.preventDefault();

    // Menghapus spasi di awal/akhir menggunakan .trim() agar input spasi saja tidak lolos sebagai nama valid.
    const namaBersih = namaBaru.trim();

    // Validasi panjang minimal 2 karakter sesuai ketentuan P04/P09 sebelum memanggil callback pembuatan label.
    if (namaBersih.length < 2) {
      setErrorBuat("Nama label minimal 2 karakter");
      return;
    }

    setErrorBuat(null);
    setSedangKirim(true);
    try {
      await onBuatLabel({ name: namaBersih, color: warnaBaru });
      // Mengosongkan input nama setelah sukses dibuat agar siap untuk input berikutnya.
      setNamaBaru("");
    } catch (err) {
      // Menampilkan pesan "nama sudah dipakai" secara eksplisit jika terjadi konflik (409) atau pesan serupa.
      // Tidak menelan error secara diam-diam agar pengguna tahu alasan label gagal dibuat.
      if (err.message.includes("409") || err.message.toLowerCase().includes("sudah")) {
        setErrorBuat("nama sudah dipakai");
      } else {
        setErrorBuat(err.message);
      }
    } finally {
      setSedangKirim(false);
    }
  }

  return (
    <div className="label-picker" style={{ marginTop: "6px" }}>
      {/* Baris badge label yang sudah terpasang + tombol buka/tutup daftar centang. */}
      <div style={{ display: "flex", flexWrap: "wrap", gap: "6px", alignItems: "center" }}>
        {labelTugas.map((label) => (
          // Menampilkan label sebagai kotak kecil berwarna dengan kontras teks otomatis.
          // Dipakai key={label.id} agar React melacak tiap item list secara stabil; tidak memakai index array karena urutan bisa berubah.
          <span
            key={label.id}
            style={{
              backgroundColor: label.color,
              color: warnaTeksKontras(label.color),
              padding: "2px 8px",
              borderRadius: "4px",
              fontSize: "0.75rem",
              fontWeight: "600",
            }}
          >
            {label.name}
          </span>
        ))}

        {/* Tombol pemicu untuk membuka atau menutup daftar centang label. */}
        {/* Dipakai type="button" agar tidak memicu submit form secara tidak sengaja jika berada di dalam elemen <form>. */}
        <button
          type="button"
          onClick={() => setTerbuka((prev) => !prev)}
          style={{ fontSize: "0.75rem", padding: "2px 8px", cursor: "pointer" }}
        >
          {terbuka ? "Tutup Label" : "Label"}
        </button>
      </div>

      {/* Conditional rendering dengan 'terbuka && ...'. */}
      {/* Dipakai agar panel centang dan form baru dirender hanya saat dibuka; tidak memakai CSS display:none saja agar elemen tidak dirender saat tertutup. */}
      {terbuka && (
        <div
          style={{
            marginTop: "8px",
            padding: "10px",
            border: "1px solid #e5e7eb",
            borderRadius: "8px",
            backgroundColor: "#ffffff",
            maxWidth: "280px",
          }}
        >
          {/* Daftar seluruh label dengan kotak centang. */}
          <div style={{ display: "flex", flexDirection: "column", gap: "6px", marginBottom: "10px" }}>
            {semuaLabel.length === 0 && (
              <small style={{ color: "#6b7280" }}>Belum ada label.</small>
            )}
            {semuaLabel.map((label) => (
              <label
                key={label.id}
                style={{ display: "flex", alignItems: "center", gap: "8px", cursor: "pointer", fontSize: "0.85rem" }}
              >
                {/* Checkbox dikontrol lewat 'checked' berdasarkan idTerpasang.has(label.id). */}
                {/* Dipakai checked + onChange agar status centang selalu selaras dengan labelTugas; tidak memakai defaultChecked karena tidak otomatis sinkron saat data berubah. */}
                <input
                  type="checkbox"
                  checked={idTerpasang.has(label.id)}
                  disabled={sedangKirim}
                  onChange={() => handleCentang(label.id)}
                />
                {/* Badge pratinjau warna label di sebelah checkbox agar mudah dikenali. */}
                <span
                  style={{
                    backgroundColor: label.color,
                    color: warnaTeksKontras(label.color),
                    padding: "1px 8px",
                    borderRadius: "4px",
                    fontSize: "0.75rem",
                    fontWeight: "600",
                  }}
                >
                  {label.name}
                </span>
              </label>
            ))}
          </div>

          <hr style={{ border: "0", borderTop: "1px solid #e5e7eb", margin: "8px 0" }} />

          {/* Form buat label baru: input nama, pemilih warna, dan tombol Buat. */}
          <form onSubmit={handleBuat} style={{ display: "flex", flexDirection: "column", gap: "6px" }}>
            <div style={{ display: "flex", gap: "6px", alignItems: "center" }}>
              {/* Input nama label dengan maxLength={30} agar selaras dengan batas VARCHAR(30) di database. */}
              <input
                type="text"
                value={namaBaru}
                onChange={(e) => setNamaBaru(e.target.value)}
                placeholder="Nama label"
                maxLength={30}
                required
                style={{ flex: 1, padding: "4px 6px", fontSize: "0.8rem" }}
              />
              {/* Pemilih warna bawaan browser (<input type="color">) sesuai ketentuan P09. */}
              <input
                type="color"
                value={warnaBaru}
                onChange={(e) => setWarnaBaru(e.target.value)}
                aria-label="Warna label"
                style={{ width: "32px", height: "28px", padding: "0", border: "none", cursor: "pointer" }}
              />
              {/* Tombol submit berlabel "Buat" sesuai ketentuan P09. */}
              <button
                type="submit"
                disabled={sedangKirim}
                style={{ padding: "4px 10px", fontSize: "0.8rem", cursor: "pointer" }}
              >
                Buat
              </button>
            </div>

            {/* Menampilkan pesan error jika ada; memakai role="alert" agar pesan error mudah terdeteksi oleh pengguna dan pembaca layar. */}
            {errorBuat && (
              <small role="alert" style={{ color: "#dc2626", fontWeight: "500" }}>
                {errorBuat}
              </small>
            )}
          </form>
        </div>
      )}
    </div>
  );
}