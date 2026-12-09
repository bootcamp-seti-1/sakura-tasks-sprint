const BASE_URL = import.meta.env.VITE_API_URL ?? "http://localhost:8000";

async function request(path, { method = "GET", body } = {}) {
  let res;
  try {
    res = await fetch(`${BASE_URL}${path}`, {
      method,
      headers: body ? { "Content-Type": "application/json" } : undefined,
      body: body ? JSON.stringify(body) : undefined,
    });
  } catch {
    throw new Error("Tidak bisa menghubungi server API. Sudah menyala di Terminal 1?");
  }
  if (!res.ok) {
    throw new Error(await bacaPesanError(res));
  }
  if (res.status === 204) {
    return null;
  }
  return res.json();
}

//* Static Data for Frontend Dashboard Display *//
const MOCK_STATISTIK = {
  status: { todo: 5, doing: 2, done: 1 },
  projects: [
    { id: 1, name: "Website Toko Kue", total: 3, selesai: 1, persen: 33 },
    { id: 2, name: "Aplikasi Kasir", total: 0, selesai: 0, persen: 0 },
    { id: 3, name: "Portal Klien", total: 0, selesai: 0, persen: 0 },
  ],
  terlambat: [
    { id: 2, project_id: 1, title: "Halaman daftar kue", due_date: "2026-11-27" },
  ],
};
export async function getStatistik(useMock = true) {
  if (useMock) {
    return MOCK_STATISTIK;
  }

  const response = await fetch(`${API_URL}/v1/statistik`);
  if (!response.ok) {
    throw new Error("Gagal mengambil data statistik");
  }
  return response.json();
}

//* --- End of Temp Section --- *// 

async function bacaPesanError(res) {
  try {
    const { detail } = await res.json();
    if (typeof detail === "string") {
      return detail;
    }
    if (Array.isArray(detail)) {
      return detail.map((d) => `${d.loc.slice(1).join(".")}: ${d.msg}`).join("; ");
    }
  } catch {
    // isi balasan bukan JSON, pakai pesan umum di bawah
  }
  return `Permintaan gagal (status ${res.status})`;
}

export function getProjects() {
  return request("/v1/projects");
}

export function getTasks({ status = "", limit = 10, offset = 0 } = {}) {
  const query = new URLSearchParams({ limit, offset });
  if (status) {
    query.set("status", status);
  }
  return request(`/v1/tasks?${query}`);
}

export function createTask(data) {
  return request("/v1/tasks", { method: "POST", body: data });
}

export function updateTask(id, perubahan) {
  return request(`/v1/tasks/${id}`, { method: "PATCH", body: perubahan });
}

export function deleteTask(id) {
  return request(`/v1/tasks/${id}`, { method: "DELETE" });
}
