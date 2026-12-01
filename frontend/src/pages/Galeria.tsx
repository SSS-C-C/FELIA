import { ChangeEvent, useEffect, useRef, useState } from "react";
import { API_BASE, apiDelete, apiGet, apiImage, apiPost, apiPostJson } from "../services/apiClient";

export type GalleryItem = {
  id: string;
  label: string;
  stage_hint: "before" | "after" | "unknown";
  created_at: string;
  image_url: string;
};

type DeviceStatus = { configured: boolean; host: string | null };

async function blobToBase64(blob: Blob): Promise<string> {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => resolve(String(reader.result).split(",")[1]);
    reader.onerror = () => reject(Error("No se pudo leer la fotografía"));
    reader.readAsDataURL(blob);
  });
}

async function urlToBase64(url: string): Promise<string> {
  const response = await fetch(url);
  if (!response.ok) throw Error("No se pudo recuperar la fotografía");
  return blobToBase64(await response.blob());
}

const STAGE_LABELS: Record<GalleryItem["stage_hint"], string> = {
  before: "ANTES",
  after: "DESPUÉS",
  unknown: "Sin asignar",
};

export default function Galeria() {
  const [items, setItems] = useState<GalleryItem[]>([]);
  const [device, setDevice] = useState<DeviceStatus | null>(null);
  const [connected, setConnected] = useState<boolean | null>(null);
  const [live, setLive] = useState(false);
  const [frame, setFrame] = useState<string | null>(null);
  const frameRef = useRef<string | null>(null);

  const [preview, setPreview] = useState<string | null>(null);
  const [label, setLabel] = useState("");
  const [stageHint, setStageHint] = useState<"unknown" | "before" | "after">("unknown");
  const [busy, setBusy] = useState(false);
  const [loading, setLoading] = useState(true);
  const [notice, setNotice] = useState("");

  async function loadItems() {
    setLoading(true);
    try {
      setItems(await apiGet<GalleryItem[]>("/gallery"));
    } catch (e) {
      setNotice(e instanceof Error ? e.message : "No se pudo cargar la galería");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    void loadItems();
    apiGet<DeviceStatus>("/device/status").then(setDevice).catch(() => setDevice(null));
  }, []);

  useEffect(() => {
    if (!live) return;
    let cancelled = false;
    const poll = async () => {
      while (!cancelled) {
        try {
          const url = await apiImage(`/device/capture?t=${Date.now()}`);
          if (cancelled) {
            URL.revokeObjectURL(url);
            break;
          }
          if (frameRef.current) URL.revokeObjectURL(frameRef.current);
          frameRef.current = url;
          setFrame(url);
        } catch (e) {
          if (!cancelled) setNotice(e instanceof Error ? e.message : "Sin vista previa");
        }
        await new Promise((r) => setTimeout(r, 1100));
      }
    };
    void poll();
    return () => {
      cancelled = true;
      if (frameRef.current) URL.revokeObjectURL(frameRef.current);
      frameRef.current = null;
      setFrame(null);
    };
  }, [live]);

  useEffect(() => {
    return () => {
      if (preview?.startsWith("blob:")) URL.revokeObjectURL(preview);
    };
  }, [preview]);

  async function testDevice() {
    setBusy(true);
    try {
      await apiPost("/device/test");
      setConnected(true);
      setNotice("ESP32-CAM responde correctamente.");
    } catch (e) {
      setConnected(false);
      setNotice(e instanceof Error ? e.message : "No responde el dispositivo");
    } finally {
      setBusy(false);
    }
  }

  async function capturePreview() {
    setBusy(true);
    try {
      const url = await apiImage(`/device/capture?t=${Date.now()}`);
      setPreview(url);
      setLive(false);
      setNotice("Fotografía capturada. Agrega una etiqueta opcional y guárdala en la galería.");
    } catch (e) {
      setNotice(e instanceof Error ? e.message : "No se pudo capturar");
    } finally {
      setBusy(false);
    }
  }

  async function uploadFile(event: ChangeEvent<HTMLInputElement>) {
    const file = event.target.files?.[0];
    if (!file) return;
    try {
      if (!file.type.startsWith("image/")) throw Error("Selecciona una imagen JPEG o PNG");
      if (file.size > 9_000_000) throw Error("La imagen supera 9 MB");
      const b64 = await blobToBase64(file);
      setPreview(`data:${file.type};base64,${b64}`);
      setLive(false);
      setNotice("Imagen cargada. Pulsa «Guardar en galería» para conservarla.");
    } catch (e) {
      setNotice(e instanceof Error ? e.message : "Archivo inválido");
    }
    event.target.value = "";
  }

  async function saveToGallery() {
    if (!preview) return;
    setBusy(true);
    try {
      const b64 = await urlToBase64(preview);
      await apiPostJson<GalleryItem>("/gallery", {
        image_base64: b64,
        label,
        stage_hint: stageHint,
      });
      setPreview(null);
      setLabel("");
      setStageHint("unknown");
      setNotice("Fotografía guardada en la galería.");
      await loadItems();
    } catch (e) {
      setNotice(e instanceof Error ? e.message : "No se pudo guardar en galería");
    } finally {
      setBusy(false);
    }
  }

  async function remove(item: GalleryItem) {
    if (!window.confirm(`¿Eliminar la foto «${item.label}» de la galería?`)) return;
    try {
      await apiDelete(`/gallery/${item.id}`);
      setItems((old) => old.filter((x) => x.id !== item.id));
    } catch (e) {
      setNotice(e instanceof Error ? e.message : "No se pudo eliminar");
    }
  }

  function resolveUrl(item: GalleryItem): string {
    return item.image_url.startsWith("/api/")
      ? `${API_BASE}${item.image_url.slice(4)}`
      : item.image_url;
  }

  return (
    <section>
      <div className="page-heading">
        <div>
          <h1 className="page-title">Galería de muestras</h1>
          <p className="page-subtitle">
            Captura o sube fotografías de muestras sin iniciar una evaluación y úsalas más tarde.
          </p>
        </div>
      </div>

      {notice && <p className="smfr-notice" role="status" style={{ marginBottom: 16 }}>{notice}</p>}

      <div className="card smfr-stage">
        <h2>Capturar o subir muestra</h2>
        <div className="smfr-device" style={{ marginBottom: 14 }}>
          <span className={`smfr-dot ${connected === true ? "is-online" : ""}`} />
          <b>ESP32-CAM</b>
          <span>
            {connected === true
              ? "Conexión verificada"
              : device?.configured
              ? "Configurada; conexión sin verificar"
              : "No configurada"}
          </span>
          <button className="btn btn-secondary" disabled={busy} onClick={() => void testDevice()}>
            Probar conexión
          </button>
        </div>

        <div className="camera-actions">
          <button
            className="btn btn-secondary"
            disabled={busy || !device?.configured}
            onClick={() => setLive((x) => !x)}
          >
            {live ? "Detener vista" : "Vista previa de cámara"}
          </button>
          <button
            className="btn btn-primary"
            disabled={busy || !device?.configured}
            onClick={() => void capturePreview()}
          >
            Capturar con ESP32-CAM
          </button>
          <label className="btn btn-secondary smfr-upload">
            Subir fotografía
            <input type="file" accept="image/png,image/jpeg" onChange={(e) => void uploadFile(e)} />
          </label>
        </div>

        {live && (
          <div className="smfr-photo">
            <img src={frame ?? ""} alt="Vista previa ESP32-CAM" />
            {!frame && <p>Obteniendo fotogramas...</p>}
          </div>
        )}

        {preview && (
          <div style={{ marginTop: 18 }}>
            <div className="smfr-photo">
              <img src={preview} alt="Muestra capturada" />
            </div>
            <div className="form-grid" style={{ marginTop: 12 }}>
              <label className="form-field">
                <span>Etiqueta de muestra (opcional)</span>
                <input
                  className="form-input"
                  placeholder="Ej. Baranda UCI Box 3"
                  value={label}
                  onChange={(e) => setLabel(e.target.value)}
                />
              </label>
              <label className="form-field">
                <span>Momento (opcional)</span>
                <select
                  className="form-input"
                  value={stageHint}
                  onChange={(e) => setStageHint(e.target.value as "unknown" | "before" | "after")}
                >
                  <option value="unknown">Sin especificar</option>
                  <option value="before">ANTES de limpieza</option>
                  <option value="after">DESPUÉS de limpieza</option>
                </select>
              </label>
            </div>
            <div className="camera-actions" style={{ marginTop: 12 }}>
              <button className="btn btn-primary" disabled={busy} onClick={() => void saveToGallery()}>
                {busy ? "Guardando..." : "Guardar en galería"}
              </button>
              <button className="btn btn-secondary" disabled={busy} onClick={() => setPreview(null)}>
                Descartar
              </button>
            </div>
          </div>
        )}
      </div>

      <div className="card smfr-stage">
        <div className="card-header">
          <div>
            <h2>Fotos guardadas ({items.length})</h2>
            <p>Disponibles para seleccionar en «Nueva evaluación».</p>
          </div>
          <button className="btn btn-secondary" onClick={() => void loadItems()} disabled={loading}>
            Actualizar
          </button>
        </div>

        {loading ? (
          <p>Cargando galería...</p>
        ) : items.length === 0 ? (
          <p>Todavía no hay fotografías en la galería.</p>
        ) : (
          <div className="smfr-gallery-grid">
            {items.map((item) => (
              <figure key={item.id} className="smfr-thumb-card">
                <div className="smfr-thumb-frame">
                  <img src={resolveUrl(item)} alt={item.label} />
                </div>
                <figcaption style={{ textAlign: "left" }}>
                  <strong>{item.label}</strong>
                  <div style={{ fontSize: 12, color: "var(--color-text-secondary)", marginTop: 4 }}>
                    {STAGE_LABELS[item.stage_hint]} · {new Date(item.created_at).toLocaleString()}
                  </div>
                </figcaption>
                <button
                  type="button"
                  className="btn btn-secondary btn-small"
                  onClick={() => void remove(item)}
                >
                  Eliminar
                </button>
              </figure>
            ))}
          </div>
        )}
      </div>
    </section>
  );
}
