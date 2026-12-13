// Mengambil alamat dasar API dari environment Vite, dengan fallback ke http://localhost:8000.
// Dipakai agar URL mudah diubah saat deploy/lingkungan berbeda tanpa mengedit kode; tidak di-hardcode saja agar fleksibel.
const BASE_URL = import.meta.env.VITE_API_URL ?? "http://localhost:8000";

// Fungsi terpusat untuk mengirim request HTTP ke backend.
// Dipakai agar header JSON, penanganan error jaringan, dan parsing status seragam; tidak menulis fetch() berulang di tiap fungsi agar tidak duplikat.
async function request(path, { method = "GET", body } = {}) {
  let res;
  try {
    // Mengirim request dengan method dan body JSON bila ada.
    // Header Content-Type hanya dipasang saat ada body agar request GET tidak mengirim header body yang tidak perlu.
    res = await fetch(`${BASE_URL}${path}`, {
      method,
      headers: body ? { "Content-Type": "application/json" } : undefined,
      body: body ? JSON.stringify(body) : undefined,
    });
  } catch {
    // Menangkap kegagalan jaringan (server mati, koneksi terputus, atau CORS) agar pesan error jelas bagi pengguna;
    // tidak membiarkan TypeError bawaan fetch yang kurang informatif.
    throw new Error("Tidak bisa menghubungi server API. Sudah menyala di Terminal 1?");
  }

  // Melempar Error bila status HTTP bukan 2xx agar pemanggil bisa masuk ke blok catch.
  // Fetch tidak otomatis melempar error untuk status 4xx/5xx, sehingga pengecekan res.ok diperlukan.
  if (!res.ok) {
    throw new Error(await bacaPesanError(res));
  }

  // Mengembalikan null untuk status 204 (No Content).
  // Tidak memanggil res.json() pada 204 karena respons kosong akan memicu error saat di-parse sebagai JSON.
  if (res.status === 204) {
    return null;
  }

  // Mengurai isi respons menjadi objek/array JSON.
  return res.json();
}

// Mengekstrak pesan error dari respons backend (terutama format detail FastAPI).
// Dipakai agar error validasi atau pesan konflik bisa terbaca rapi di UI; tidak langsung memakai res.statusText karena sering kosong atau kurang jelas.
async function bacaPesanError(res) {
  try {
    const { detail } = await res.json();
    // Jika detail berupa string langsung (misalnya HTTPException dengan detail teks).
    if (typeof detail === "string") {
      return detail;
    }
    // Jika detail berupa array error validasi Pydantic, gabungkan lokasi field dan pesannya.
    if (Array.isArray(detail)) {
      return detail.map((d) => `${d.loc.slice(1).join(".")}: ${d.msg}`).join("; ");
    }
  } catch {
    // Diabaikan jika respons bukan JSON valid agar fallback pesan status tetap berjalan.
  }
  return `Permintaan gagal (status ${res.status})`;
}

// --- Fungsi API bawaan (Projects & Tasks) ---

// Mengambil daftar project.
export function getProjects() {
  return request("/v1/projects");
}

// Mengambil daftar task dengan query parameter opsional (status, limit, offset).
// Dipakai URLSearchParams agar query string aman dan rapi; tidak menggabungkan string manual yang rawan salah tanda & atau ?.
export function getTasks({ status = "", limit = 10, offset = 0 } = {}) {
  const query = new URLSearchParams({ limit, offset });
  if (status) {
    query.set("status", status);
  }
  return request(`/v1/tasks?${query}`);
}

// Membuat task baru via POST.
export function createTask(data) {
  return request("/v1/tasks", { method: "POST", body: data });
}

// Mengubah sebagian data task via PATCH.
// Dipakai PATCH (bukan PUT) karena hanya mengubah field tertentu dari task yang sudah ada.
export function updateTask(id, perubahan) {
  return request(`/v1/tasks/${id}`, { method: "PATCH", body: perubahan });
}

// Menghapus task berdasarkan id via DELETE.
export function deleteTask(id) {
  return request(`/v1/tasks/${id}`, { method: "DELETE" });
}

// --- Mock Sementara untuk Uji UI P09 (Sebelum Backend P04 Siap) ---
// Dipakai localStorage agar data hasil buat/pasang/lepas label tetap ada saat halaman di-refresh,
// serta meniru aturan backend P04 (409 duplikat nama & PUT mengganti seluruh label tugas).
// Tidak memakai state/variabel memori saja karena akan hilang saat F5; tidak memakai JSON statis hardcoded saja agar bisa menambah, menguji duplikat, dan melepas label.

const KUNCI_MOCK_LABELS = "sakura_p09_mock_labels";
const KUNCI_MOCK_TASK_LABELS = "sakura_p09_mock_task_labels";

// Membaca daftar label mock dari localStorage; awalannya [] karena belum ada label sama sekali.
function bacaMockLabels() {
  try {
    const raw = localStorage.getItem(KUNCI_MOCK_LABELS);
    return raw ? JSON.parse(raw) : [];
  } catch {
    // Mengembalikan [] jika data rusak agar aplikasi tidak crash saat membaca storage.
    return [];
  }
}

// Menyimpan daftar label mock ke localStorage.
function simpanMockLabels(labels) {
  localStorage.setItem(KUNCI_MOCK_LABELS, JSON.stringify(labels));
}

// Membaca mapping label per tugas dalam bentuk objek { [taskId]: [labelId, ...] }.
// Dipakai objek terpetakan per taskId agar tiap tugas bisa punya daftar label sendiri tanpa bercampur.
function bacaMockTaskLabels() {
  try {
    const raw = localStorage.getItem(KUNCI_MOCK_TASK_LABELS);
    return raw ? JSON.parse(raw) : {};
  } catch {
    return {};
  }
}

// Menyimpan mapping label per tugas ke localStorage.
function simpanMockTaskLabels(data) {
  localStorage.setItem(KUNCI_MOCK_TASK_LABELS, JSON.stringify(data));
}

// Mengambil seluruh daftar label (meniru GET /v1/labels).
export async function getLabels() {
  return bacaMockLabels();
}

// Membuat label baru dan menolak nama kembar (meniru status 409 pada POST /v1/labels).
export async function createLabel(data) {
  const labels = bacaMockLabels();
  // Normalisasi dengan trim() dan toLowerCase() agar "Bug" dan "bug" dianggap kembar;
  // tidak memakai perbandingan === langsung agar variasi huruf kapital tetap terdeteksi.
  const namaNormal = data.name.trim().toLowerCase();

  const kembar = labels.some((label) => label.name.trim().toLowerCase() === namaNormal);
  if (kembar) {
    throw new Error("409: nama sudah dipakai");
  }

  // Menghasilkan id baru berdasarkan id terbesar yang ada + 1.
  // Tidak memakai labels.length + 1 karena jika ada label dihapus/diubah, panjang array bisa bentrok dengan id yang sudah ada.
  const nextId = labels.reduce((max, item) => Math.max(max, item.id), 0) + 1;
  const labelBaru = {
    id: nextId,
    name: data.name.trim(),
    color: data.color,
  };

  simpanMockLabels([...labels, labelBaru]);
  return labelBaru;
}

// Mengambil daftar label milik satu tugas (meniru GET /v1/tasks/{id}/labels).
export async function getTaskLabels(taskId) {
  const labels = bacaMockLabels();
  const mapping = bacaMockTaskLabels();
  // Memakai Set untuk mencegah id ganda dan .filter(Boolean) untuk membuang id yang tidak ditemukan.
  const idsUnik = [...new Set(mapping[taskId] ?? [])];
  return idsUnik.map((id) => labels.find((l) => l.id === id)).filter(Boolean);
}

// Mengganti seluruh label tugas dengan daftar id baru (meniru PUT /v1/tasks/{id}/labels).
// Dipakai replace penuh (mapping[taskId] = idsValidUnik) sesuai perilaku PUT, bukan append/tambah saja,
// sehingga melepas centang atau mengirim [] benar-benar menghapus label yang tidak lagi dipilih.
export async function updateTaskLabels(taskId, labelIds) {
  const labels = bacaMockLabels();
  const mapping = bacaMockTaskLabels();

  const idsValidUnik = [...new Set(labelIds)].filter((id) => labels.some((l) => l.id === id));
  mapping[taskId] = idsValidUnik;
  simpanMockTaskLabels(mapping);

  return idsValidUnik.map((id) => labels.find((l) => l.id === id)).filter(Boolean);
} 

export function getTrashTasks() {
  return request("/v1/tasks/sampah");
}

export function restoreTask(id) {
  return request(`/v1/tasks/${id}/pulihkan`, { method: "POST" });
}