export const API_BASE: string = import.meta.env.VITE_API_BASE ?? "/api";

export class ApiClientError extends Error {
  code: string;

  constructor(message: string, code = "UNKNOWN_ERROR") {
    super(message);
    this.name = "ApiClientError";
    this.code = code;
  }
}

async function parseError(response: Response): Promise<ApiClientError> {
  let code = "UNKNOWN_ERROR";
  let message = `Error HTTP ${response.status}`;
  try {
    const body: unknown = await response.json();
    const error = (body as { error?: { code?: string; message?: string } }).error;
    if (error) {
      code = error.code ?? code;
      message = error.message ?? message;
    } else {
      const detail = (body as { detail?: unknown }).detail;
      if (typeof detail === "string") message = detail;
      else if (Array.isArray(detail)) message = detail.map(item => {
        const entry = item as { loc?: unknown[]; msg?: string };
        return `${Array.isArray(entry.loc) ? entry.loc.join(".") + ": " : ""}${entry.msg ?? "Dato inválido"}`;
      }).join("; ");
    }
  } catch {
    // El cuerpo no era JSON; se conserva el mensaje por defecto.
  }
  if (response.status === 404 && response.url.includes("/api/")) {
    message = `Ruta no encontrada (${new URL(response.url).pathname}). Es posible que el frontend esté conectado a un backend antiguo o a un puerto incorrecto. Reinicia el servidor FastAPI de esta versión y verifica http://127.0.0.1:8011/docs.`;
  }
  return new ApiClientError(message, code);
}

export async function apiGet<T>(path: string): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`);
  if (!response.ok) {
    throw await parseError(response);
  }
  return (await response.json()) as T;
}
export async function apiPost<T>(path: string): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, { method: "POST" });
  if (!response.ok) throw await parseError(response);
  return (await response.json()) as T;
}

export async function apiImage(path: string): Promise<string> {
  const response = await fetch(`${API_BASE}${path}`, { cache: "no-store" });
  if (!response.ok) throw await parseError(response);
  return URL.createObjectURL(await response.blob());
}

export async function apiPostJson<T>(path: string, payload: unknown): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    method: "POST", headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!response.ok) throw await parseError(response);
  return (await response.json()) as T;
}

export async function apiPutJson<T>(path: string, payload: unknown): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    method: "PUT", headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!response.ok) throw await parseError(response);
  return (await response.json()) as T;
}

export async function apiDelete(path: string): Promise<void> {
  const response = await fetch(`${API_BASE}${path}`, { method: "DELETE" });
  if (!response.ok) throw await parseError(response);
}
