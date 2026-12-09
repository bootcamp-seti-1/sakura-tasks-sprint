import { useEffect, useState } from "react";
import { getStatistik } from "../api";

export default function Dashboard() {
  const [data, setData] = useState(null);

  useEffect(() => {
    getStatistik().then((res) => setData(res));
  }, []);

  if (!data) {
    return <p>Memuat...</p>;
  }

  return (
    <div>
      <h2>Dashboard</h2>

      <div className="h-stack">
        <div className="v-stack h3">
          <div className="d-card" id="d-todo" />
          <div className="d-card" id="d-doing" />
          <div className="d-card" id="d-done" />
        </div>
        
        <div className="v-stack h-6" id="d-progress">
          {
            // Progress cards
          }
        </div>
        
        <div className="v-stack h3" id="d-late">
          {
            // Past Due Cards
          }
        </div>
      </div>
    </div>
  )
}
