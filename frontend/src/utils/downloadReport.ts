const API_BASE: string = import.meta.env.VITE_API_BASE ?? "/api";

export function downloadDemoReport(evaluationCode: string): void {
  const url = `${API_BASE}/reports/demo/${encodeURIComponent(evaluationCode)}/pdf`;
  window.location.assign(url);
}
