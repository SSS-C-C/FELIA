import { PointerEvent, useRef, useState } from "react";

export type RoiMethod = "WHOLE_IMAGE" | "RECTANGLE" | "CIRCLE";
export type RoiConfig = Record<string, number> | null;

type Props = {
  imageUrl: string;
  method: RoiMethod;
  config: RoiConfig;
  onChangeMethod: (method: RoiMethod) => void;
  onChangeConfig: (config: RoiConfig) => void;
};

type Point = { x: number; y: number };

export default function RoiSelector({
  imageUrl,
  method,
  config,
  onChangeMethod,
  onChangeConfig,
}: Props) {
  const imgRef = useRef<HTMLImageElement | null>(null);
  const [natural, setNatural] = useState<{ w: number; h: number }>({ w: 0, h: 0 });
  const [dragStart, setDragStart] = useState<Point | null>(null);

  function toImagePoint(event: PointerEvent<HTMLDivElement>): Point | null {
    const img = imgRef.current;
    if (!img || !img.naturalWidth || !img.naturalHeight) return null;
    const rect = img.getBoundingClientRect();
    if (!rect.width || !rect.height) return null;
    const x = Math.round(((event.clientX - rect.left) / rect.width) * img.naturalWidth);
    const y = Math.round(((event.clientY - rect.top) / rect.height) * img.naturalHeight);
    return {
      x: Math.max(0, Math.min(img.naturalWidth, x)),
      y: Math.max(0, Math.min(img.naturalHeight, y)),
    };
  }

  function handlePointerDown(event: PointerEvent<HTMLDivElement>) {
    if (method === "WHOLE_IMAGE") return;
    const pt = toImagePoint(event);
    if (!pt) return;
    event.currentTarget.setPointerCapture(event.pointerId);
    setDragStart(pt);
  }

  function handlePointerMove(event: PointerEvent<HTMLDivElement>) {
    if (!dragStart || method === "WHOLE_IMAGE") return;
    const pt = toImagePoint(event);
    if (!pt) return;
    if (method === "RECTANGLE") {
      const x = Math.min(dragStart.x, pt.x);
      const y = Math.min(dragStart.y, pt.y);
      const w = Math.max(1, Math.abs(pt.x - dragStart.x));
      const h = Math.max(1, Math.abs(pt.y - dragStart.y));
      onChangeConfig({ x, y, w, h });
    } else if (method === "CIRCLE") {
      const radius = Math.max(1, Math.round(Math.hypot(pt.x - dragStart.x, pt.y - dragStart.y)));
      onChangeConfig({ cx: dragStart.x, cy: dragStart.y, radius });
    }
  }

  function handlePointerUp() {
    setDragStart(null);
  }

  return (
    <div className="smfr-roi-box">
      <h3>Región de interés (ROI)</h3>
      <p>
        Puedes analizar toda la imagen o delimitar manualmente la zona de la superficie sobre la fotografía ANTES.
      </p>
      <div className="smfr-roi-controls">
        {(
          [
            ["WHOLE_IMAGE", "Toda la imagen"],
            ["RECTANGLE", "Rectángulo"],
            ["CIRCLE", "Círculo"],
          ] as [RoiMethod, string][]
        ).map(([value, label]) => (
          <button
            key={value}
            type="button"
            className={`btn btn-small ${method === value ? "btn-primary" : "btn-secondary"}`}
            onClick={() => {
              onChangeMethod(value);
              onChangeConfig(null);
            }}
          >
            {label}
          </button>
        ))}
        {method !== "WHOLE_IMAGE" && config && (
          <button
            type="button"
            className="btn btn-secondary btn-small"
            onClick={() => onChangeConfig(null)}
          >
            Limpiar selección
          </button>
        )}
      </div>

      {method !== "WHOLE_IMAGE" && (
        <div style={{ display: "grid", justifyItems: "center", gap: 8 }}>
          <div
            className="smfr-roi-canvas"
            onPointerDown={handlePointerDown}
            onPointerMove={handlePointerMove}
            onPointerUp={handlePointerUp}
          >
            <img
              ref={imgRef}
              src={imageUrl}
              alt="Selector de ROI sobre ANTES"
              onLoad={(e) =>
                setNatural({
                  w: e.currentTarget.naturalWidth,
                  h: e.currentTarget.naturalHeight,
                })
              }
            />
            {natural.w > 0 && natural.h > 0 && config && (
              <svg
                className="smfr-roi-svg"
                viewBox={`0 0 ${natural.w} ${natural.h}`}
                preserveAspectRatio="none"
              >
                {method === "RECTANGLE" && "w" in config && (
                  <rect
                    x={config.x}
                    y={config.y}
                    width={config.w}
                    height={config.h}
                    fill="rgba(0, 223, 171, 0.14)"
                    stroke="#00dfab"
                    strokeWidth={Math.max(2, natural.w * 0.004)}
                  />
                )}
                {method === "CIRCLE" && "radius" in config && (
                  <circle
                    cx={config.cx}
                    cy={config.cy}
                    r={config.radius}
                    fill="rgba(0, 223, 171, 0.14)"
                    stroke="#00dfab"
                    strokeWidth={Math.max(2, natural.w * 0.004)}
                  />
                )}
              </svg>
            )}
          </div>
          <small>
            {config
              ? method === "RECTANGLE"
                ? `Rectángulo seleccionado: x=${config.x}, y=${config.y}, ${config.w}×${config.h} px`
                : `Círculo seleccionado: centro (${config.cx}, ${config.cy}), radio ${config.radius} px`
              : "Haz clic y arrastra sobre la imagen ANTES para delimitar la región de interés."}
          </small>
        </div>
      )}
    </div>
  );
}
