const PILIHAN_URUTAN = [
  { label: "Terbaru dibuat", sort: "id", order: "desc" },
  { label: "Tenggat terdekat", sort: "due_date", order: "asc" },
  { label: "Prioritas tertinggi", sort: "priority", order: "asc" },
];

export default function FilterBar({ projects, filter, onUbahFilter }) {
  function kirimCari(e) {
    e.preventDefault();
    onUbahFilter({ q: filter.inputQ });
  }

  function ubahUrutan(e) {
    const [sort, order] = e.target.value.split(":");
    onUbahFilter({ sort, order });
  }

  const nilaiUrutan = `${filter.sort}:${filter.order}`;

  return (
    <form className="filter-bar" onSubmit={kirimCari}>
      <input
        type="text"
        placeholder="Cari judul tugas..."
        value={filter.inputQ}
        onChange={(e) => onUbahFilter({ inputQ: e.target.value }, false)}
      />
      <button type="submit">Cari</button>
      <select
        value={filter.project_id}
        onChange={(e) => onUbahFilter({ project_id: e.target.value })}
      >
        <option value="">Semua proyek</option>
        {projects.map((p) => (
          <option key={p.id} value={p.id}>
            {p.name}
          </option>
        ))}
      </select>
      <select value={nilaiUrutan} onChange={ubahUrutan}>
        {PILIHAN_URUTAN.map((u) => (
          <option key={`${u.sort}:${u.order}`} value={`${u.sort}:${u.order}`}>
            {u.label}
          </option>
        ))}
      </select>
    </form>
  );
}