import { FormEvent, useEffect, useState } from "react";
import { apiGet, apiPost, apiPostJson, apiPutJson } from "../services/apiClient";

type DeviceStatus = { configured: boolean; host: string | null; capture_endpoint: string };

export default function Configuracion() {
  const [device, setDevice] = useState<DeviceStatus | null>(null);
  const [host, setHost] = useState("");
  const [endpoint, setEndpoint] = useState("/capture");
  const [busy, setBusy] = useState(false);
  const [notice, setNotice] = useState("");
  const [lockExposure, setLockExposure] = useState(true);
  const [aecValue, setAecValue] = useState(300);
  const [agcGain, setAgcGain] = useState(4);

  useEffect(() => {
    apiGet<DeviceStatus>("/device/status")
      .then((d) => {
        setDevice(d);
        setHost(d.host ?? "");
        setEndpoint(d.capture_endpoint ?? "/capture");
      })
      .catch(() => setDevice(null));
  }, []);

  async function saveDevice(e: FormEvent) {
    e.preventDefault();
    setBusy(true);
    setNotice("");
    try {
      const updated = await apiPutJson<DeviceStatus>("/device/config", {
        esp32_host: host.trim() || null,
        esp32_capture_endpoint: endpoint.trim() || "/capture",
      });
      setDevice(updated);
      setHost(updated.host ?? "");
      setEndpoint(updated.capture_endpoint);
      setNotice("Configuración de ESP32-CAM guardada en el backend.");
    } catch (err) {
      setNotice(err instanceof Error ? err.message : "No se pudo guardar la configuración");
    } finally {
      setBusy(false);
    }
  }

  async function testConnection() {
    setBusy(true);
    setNotice("");
    try {
      await apiPost("/device/test");
      setNotice("ESP32-CAM responde correctamente.");
    } catch (err) {
      setNotice(err instanceof Error ? err.message : "No responde la ESP32-CAM");
    } finally {
      setBusy(false);
    }
  }

  async function applyCameraSettings() {
    setBusy(true);
    setNotice("");
    try {
      await apiPostJson("/device/camera/settings", {
        lock_exposure: lockExposure,
        aec_value: aecValue,
        agc_gain: agcGain,
      });
      setNotice("Ajustes de exposición enviados a la ESP32-CAM.");
    } catch (err) {
      setNotice(err instanceof Error ? err.message : "No se pudo aplicar los ajustes de cámara");
    } finally {
      setBusy(false);
    }
  }

  return (
    <section>
      <div className="page-heading">
        <div>
          <h1 className="page-title">Configuración</h1>
          <p className="page-subtitle">Dispositivo, adquisición, procesamiento y sistema.</p>
        </div>
      </div>

      {notice && <p className="smfr-notice" role="status" style={{ marginBottom: 16 }}>{notice}</p>}

      <div className="settings-grid">
        <div className="card">
          <div className="card-header">
            <div>
              <h2>Dispositivo de adquisición</h2>
              <p>Configuración leída y persistida en backend/.env</p>
            </div>
            <span className={`badge ${device?.configured ? "badge--ok" : ""}`}>
              {device?.configured ? "Configurado" : "Sin conexión"}
            </span>
          </div>
          <form className="config-form" onSubmit={(e) => void saveDevice(e)}>
            <label className="form-field">
              <span>Host / IP de ESP32-CAM</span>
              <input
                className="form-input"
                placeholder="http://192.168.1.50"
                value={host}
                onChange={(e) => setHost(e.target.value)}
              />
            </label>
            <label className="form-field">
              <span>Endpoint de captura</span>
              <input
                className="form-input"
                placeholder="/capture"
                value={endpoint}
                onChange={(e) => setEndpoint(e.target.value)}
              />
            </label>
            <div className="camera-actions" style={{ marginTop: 12 }}>
              <button className="btn btn-primary" type="submit" disabled={busy}>
                Guardar dispositivo
              </button>
              <button
                className="btn btn-secondary"
                type="button"
                disabled={busy || !device?.configured}
                onClick={() => void testConnection()}
              >
                Probar conexión
              </button>
            </div>
          </form>
        </div>

        <div className="card">
          <h2>Exposición y ganancia (ESP32-CAM)</h2>
          <p>Fija los parámetros del sensor OV2640 para evitar cambios de brillo entre ANTES y DESPUÉS.</p>
          <label className="smfr-confirm" style={{ margin: "12px 0" }}>
            <input
              type="checkbox"
              checked={lockExposure}
              onChange={(e) => setLockExposure(e.target.checked)}
            />
            Bloquear exposición y ganancia automática (recomendado bajo luz UV)
          </label>
          <div className="form-grid">
            <label className="form-field">
              <span>Exposición manual (0–1200)</span>
              <input
                className="form-input"
                type="number"
                min={0}
                max={1200}
                value={aecValue}
                disabled={!lockExposure}
                onChange={(e) => setAecValue(Number(e.target.value))}
              />
            </label>
            <label className="form-field">
              <span>Ganancia manual (0–30)</span>
              <input
                className="form-input"
                type="number"
                min={0}
                max={30}
                value={agcGain}
                disabled={!lockExposure}
                onChange={(e) => setAgcGain(Number(e.target.value))}
              />
            </label>
          </div>
          <div style={{ marginTop: 12 }}>
            <button
              className="btn btn-secondary"
              type="button"
              disabled={busy || !device?.configured}
              onClick={() => void applyCameraSettings()}
            >
              Aplicar en ESP32-CAM
            </button>
          </div>
        </div>

        <div className="card">
          <h2>Procesamiento</h2>
          <dl className="detail-list">
            <div><dt>Segmentación</dt><dd>Otsu (umbral calculado en ANTES)</dd></div>
            <div><dt>Selección espectral</dt><dd>Canal RGB + filtro HSV según gel</dd></div>
            <div><dt>ROI soportadas</dt><dd>WHOLE_IMAGE, RECTANGLE y CIRCLE</dd></div>
            <div><dt>Estado</dt><dd>Experimental (requiere validación)</dd></div>
          </dl>
        </div>

        <div className="card">
          <h2>Sistema</h2>
          <dl className="detail-list">
            <div><dt>Aplicación</dt><dd>FELIA</dd></div>
            <div><dt>Backend</dt><dd>FastAPI</dd></div>
            <div><dt>Frontend</dt><dd>React + TypeScript</dd></div>
            <div><dt>Persistencia</dt><dd>SQLite + archivos locales</dd></div>
          </dl>
        </div>
      </div>
    </section>
  );
}
