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

export function createTask(data) {
  return request("/v1/tasks", { method: "POST", body: data });
}

export function updateTask(id, perubahan) {
  return request(`/v1/tasks/${id}`, { method: "PATCH", body: perubahan });
}

export function deleteTask(id) {
  return request(`/v1/tasks/${id}`, { method: "DELETE" });
}
