// Mengambil alamat dasar API dari environment Vite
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
    const error = new Error(await bacaPesanError(res));
    error.status = res.status;
    throw error;
  }

  if (res.status === 204) return null;
  return res.json();
} 

async function bacaPesanError(res) {
  try {
    const { detail } = await res.json();
    if (typeof detail === "string") return detail;
    if (Array.isArray(detail)) {
      return detail.map((d) => `${d.loc.slice(1).join(".")}: ${d.msg}`).join("; ");
    }
  } catch {}
  return `Permintaan gagal (status ${res.status})`;
}

export function getProjects() {
  return request("/v1/projects");
}

export function getTasks({
  status = "",
  q = "",
  project_id = "",
  sort = "",
  order = "",
  limit = 10,
  offset = 0,
} = {}) {
  const query = new URLSearchParams({ limit, offset });
  if (status) query.set("status", status);
  if (q.trim()) query.set("q", q.trim());
  if (project_id) query.set("project_id", project_id);
  if (sort) query.set("sort", sort);
  if (order) query.set("order", order);
  return request(`/v1/tasks?${query}`);
}
export function createTask(data) { return request("/v1/tasks", { method: "POST", body: data }); }
export function updateTask(id, perubahan) { return request(`/v1/tasks/${id}`, { method: "PATCH", body: perubahan }); }
export function deleteTask(id) { return request(`/v1/tasks/${id}`, { method: "DELETE" }); }

// --- Tempat Sampah (P04) ---
export function getTrashTasks() { return request("/v1/tasks/sampah"); }
export function restoreTask(id) { return request(`/v1/tasks/${id}/pulihkan`, { method: "POST" }); }

// --- Komentar & Riwayat (P08/P03) ---
export function getComments(taskId) { return request(`/v1/tasks/${taskId}/comments`); }
export function createComment(taskId, data) { return request(`/v1/tasks/${taskId}/comments`, { method: "POST", body: data }); }
export function getActivities(taskId) { return request(`/v1/tasks/${taskId}/activities`); }

export const URL_EKSPOR_CSV = `${BASE_URL}/v1/tasks/ekspor.csv`;

export async function imporTasks(file) {
  const formData = new FormData();
  formData.append("file", file);

  let res;
  try {
    res = await fetch(`${BASE_URL}/v1/tasks/impor`, {
      method: "POST",
      body: formData,
    });
  } catch {
    throw new Error("Tidak bisa menghubungi server API. Sudah menyala di Terminal 1?");
  }

  const data = await res.json().catch(() => ({}));

  if (res.status === 422 && Array.isArray(data?.detail?.kesalahan)) {
    return { ok: false, kesalahan: data.detail.kesalahan };
  }

  if (!res.ok) {
    const pesan =
      typeof data?.detail === "string"
        ? data.detail
        : `Permintaan gagal (status ${res.status})`;
    throw new Error(pesan);
  }

  return { ok: true, diimpor: data.diimpor };
}
// --- Label (P09) ---
// Menggunakan API backend asli (Mock sudah dihapus)
export function getLabels() { return request("/v1/labels"); }
export function createLabel(data) { return request("/v1/labels", { method: "POST", body: data }); }
export function getTaskLabels(taskId) { return request(`/v1/tasks/${taskId}/labels`); }
export function updateTaskLabels(taskId, labelIds) { 
  return request(`/v1/tasks/${taskId}/labels`, { method: "PUT", body: { label_ids: labelIds } }); 
}

export function getStatistik() {
  return request("/v1/statistik");
}