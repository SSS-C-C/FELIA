import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { apiDelete, apiGet } from "../services/apiClient";

type Row = {
  id: string;
  created_at: string;
  establishment: string;
  area: string;
  surface: string;
  fr_before: number;
  fr_after: number;
  reduction: number | null;
};

function csvEscape(value: string | number | null): string {
  const text = value === null ? "" : String(value);
  return `"${text.replace(/"/g, '""')}"`;
}

export default function Historial() {
  const [rows, setRows] = useState<Row[]>([]);
  const [q, setQ] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    apiGet<Row[]>("/evaluations")
      .then(setRows)
      .catch((e) => setError(e instanceof Error ? e.message : "Error de conexión"))
      .finally(() => setLoading(false));
  }, []);

  async function remove(id: string) {
    if (!window.confirm("¿Eliminar definitivamente esta evaluación y sus imágenes? Esta acción no se puede deshacer.")) {
      return;
    }
    try {
      await apiDelete(`/evaluations/${id}`);
      setRows((old) => old.filter((r) => r.id !== id));
      setError("");
    } catch (e) {
      setError(e instanceof Error ? e.message : "No se pudo eliminar");
    }
  }

  const filtered = rows.filter((r) =>
    Object.values(r).join(" ").toLowerCase().includes(q.toLowerCase())
  );

  function exportCsv() {
    const headers = [
      "ID",
      "Fecha (UTC)",
      "Establecimiento",
      "Área",
      "Superficie",
      "FR Antes (%)",
      "FR Después (%)",
      "Reducción (%)",
    ];
    const lines = [
      headers.map(csvEscape).join(","),
      ...filtered.map((r) =>
        [
          r.id,
          r.created_at,
          r.establishment,
          r.area,
          r.surface,
          r.fr_before.toFixed(3),
          r.fr_after.toFixed(3),
          r.reduction === null ? "" : r.reduction.toFixed(2),
        ]
          .map(csvEscape)
          .join(",")
      ),
    ];
    const blob = new Blob(["\uFEFF" + lines.join("\r\n")], { type: "text/csv;charset=utf-8;" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = "FELIA_historial.csv";
    document.body.append(link);
    link.click();
    link.remove();
    setTimeout(() => URL.revokeObjectURL(url), 5000);
  }

  return (
    <section>
      <div className="page-heading">
        <div>
          <h1 className="page-title">Historial de evaluaciones</h1>
          <p className="page-subtitle">Registros guardados localmente.</p>
        </div>
        <div className="camera-actions">
          <button
            type="button"
            className="btn btn-secondary"
            disabled={filtered.length === 0}
            onClick={exportCsv}
          >
            Exportar CSV
          </button>
          <Link className="btn btn-primary" to="/nueva-evaluacion">+ Nueva evaluación</Link>
        </div>
      </div>
      <div className="card" style={{ padding: 20 }}>
        <input
          className="form-input"
          placeholder="Buscar establecimiento, superficie o ID"
          value={q}
          onChange={(e) => setQ(e.target.value)}
        />
        {loading && <p>Cargando evaluaciones...</p>}
        {error && <p role="alert">{error}</p>}
        {!loading && !error && filtered.length === 0 && (
          <p>No hay evaluaciones guardadas que coincidan con la búsqueda.</p>
        )}
        {filtered.length > 0 && (
          <div className="table-wrap">
            <table className="data-table">
              <thead>
                <tr>
                  <th>Establecimiento / área</th>
                  <th>Superficie</th>
                  <th>Antes</th>
                  <th>Después</th>
                  <th>Reducción</th>
                  <th>Acciones</th>
                </tr>
              </thead>
              <tbody>
                {filtered.map((r) => (
                  <tr key={r.id}>
                    <td>{r.establishment}<small>{r.area}</small></td>
                    <td>{r.surface}</td>
                    <td>{r.fr_before.toFixed(3)} %</td>
                    <td>{r.fr_after.toFixed(3)} %</td>
                    <td>{r.reduction === null ? "No calculable" : `${r.reduction.toFixed(2)} %`}</td>
                    <td>
                      <div className="camera-actions">
                        <Link className="btn btn-secondary btn-small" to={`/historial/${r.id}`}>Ver detalle</Link>
                        <button type="button" className="btn btn-secondary btn-small" onClick={() => void remove(r.id)}>
                          Eliminar
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </section>
  );
}
