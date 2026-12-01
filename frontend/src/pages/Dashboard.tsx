import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { apiGet } from "../services/apiClient";

type Row={id:string;created_at:string;establishment:string;area:string;surface:string;fr_before:number;fr_after:number;reduction:number|null};

export default function Dashboard(){
 const [rows,setRows]=useState<Row[]>([]);
 const [draftCount,setDraftCount]=useState<number|null>(null);
 const [device,setDevice]=useState<{configured:boolean;host:string|null}|null>(null);
 const [reachable,setReachable]=useState<boolean|null>(null);
 const [checking,setChecking]=useState(false);
 const [deviceError,setDeviceError]=useState("");
 const [loading,setLoading]=useState(true);
 const [error,setError]=useState("");

 async function checkDevice(){
  setChecking(true);
  try{
   await apiGet<{configured:boolean;host:string|null}>("/device/status").then(setDevice);
   const base=import.meta.env.VITE_API_BASE??"/api";
   const response=await fetch(`${base}/device/test`,{method:"POST"});
   setReachable(response.ok);
   setDeviceError(response.ok?"Conexión verificada":"No se pudo contactar el dispositivo");
  }catch(e){
   setReachable(false);
   setDeviceError(e instanceof Error?e.message:"Sin conexión");
  }finally{setChecking(false)}
 }

 useEffect(()=>{apiGet<unknown[]>("/drafts").then(items=>setDraftCount(items.length)).catch(()=>setDraftCount(null))},[]);
 useEffect(()=>{apiGet<Row[]>("/evaluations").then(setRows).catch(e=>setError(e instanceof Error?e.message:"Error al consultar historial")).finally(()=>setLoading(false))},[]);
 useEffect(()=>{apiGet<{configured:boolean;host:string|null}>("/device/status").then(setDevice).catch(()=>setDevice(null))},[]);

 const valid=rows.filter(r=>r.reduction!==null);
 const avg=valid.length?valid.reduce((s,r)=>s+(r.reduction??0),0)/valid.length:null;
 const last=rows[0];

 return <section>
  <div className="page-heading"><div><h1 className="page-title">Dashboard</h1><p className="page-subtitle">Resumen de evaluaciones guardadas localmente.</p></div><Link className="btn btn-primary" to="/nueva-evaluacion">+ Nueva evaluación</Link></div>
  {error&&<div className="demo-banner" role="alert">No se pudo cargar el historial: {error}. Comprueba que FastAPI esté activo.</div>}
  <div className="metric-grid">
   <article className="metric-card"><span>Evaluaciones guardadas</span><strong>{loading?"…":rows.length}</strong><small>Registros locales</small></article>
   <article className="metric-card"><span>Reducción media de fluorescencia</span><strong>{avg===null?"—":`${avg.toFixed(2)}%`}</strong><small>Evaluaciones con reducción calculable ({valid.length})</small></article>
   <article className="metric-card"><span>Última evaluación</span><strong className="metric-small">{last?.surface??"—"}</strong><small>{last?`${last.establishment} · ${last.area}`:"Sin registros"}</small></article>
   <article className="metric-card"><span>Borradores pendientes</span><strong>{draftCount===null?"—":draftCount}</strong><small>{draftCount===null?"Sin datos":`${draftCount} en espera`}</small></article>
   <article className="metric-card"><span>Dispositivo</span><strong className="metric-small">{reachable===true?"Conectada":reachable===false?"Sin conexión":device?.configured?"Sin verificar":"No configurada"}</strong><small>ESP32-CAM · {device?.host??"Sin host configurado"}</small></article>
  </div>

  <div className="card" style={{padding:20,marginBottom:20}}>
   <div className="card-header">
    <div><h2>Estado de conexión ESP32-CAM</h2><p>{deviceError||"Comprueba que la cámara esté disponible antes de capturar fotografías."}</p><p><b>Configuración:</b> {device?.configured?"Disponible":"Pendiente"} · <b>Host:</b> {device?.host??"No establecido"}</p></div>
    <button className="btn btn-secondary" disabled={checking} onClick={()=>void checkDevice()}>{checking?"Comprobando...":"Comprobar conexión"}</button>
   </div>
  </div>

  <div className="content-grid content-grid--wide">
   <div className="card" style={{padding:20}}>
    <h2>Reducción de fluorescencia en evaluaciones recientes</h2>
    <p>Últimos cinco registros con reducción calculable; valores negativos representan un aumento.</p>
    {!loading&&rows.length===0&&<p>Todavía no hay datos para graficar.</p>}
    <div className="bar-chart">{rows.filter(r=>r.reduction!==null).slice(0,5).reverse().map(r=><div className="bar-row" key={r.id}><span>{r.surface}</span><div className="bar-track"><div className="bar-fill" style={{width:`${Math.min(Math.max(r.reduction??0,0),100)}%`}}/></div><strong>{r.reduction?.toFixed(2)}%</strong></div>)}</div>
   </div>
   <div className="card" style={{padding:20}}>
    <h2>Accesos rápidos</h2>
    <div className="action-grid">
      <Link className="btn btn-secondary" to="/nueva-evaluacion">Realizar nueva evaluación</Link>
      <Link className="btn btn-secondary" to="/galeria">Abrir galería de muestras</Link>
      <Link className="btn btn-secondary" to="/borradores">Abrir mis borradores</Link>
      <Link className="btn btn-secondary" to="/historial">Consultar historial</Link>
      <Link className="btn btn-secondary" to="/reportes">Consultar reportes</Link>
    </div>
    <p className="method-note">Los registros se almacenan en la computadora donde se ejecuta FastAPI.</p>
   </div>
  </div>

  <div className="card table-card">
   <div className="card-header"><div><h2>Evaluaciones recientes</h2><p>Registros guardados del historial</p></div><Link className="btn btn-secondary btn-small" to="/historial">Ver historial</Link></div>
   {loading?<p style={{padding:20}}>Cargando...</p>:rows.length===0?<p style={{padding:20}}>No hay evaluaciones guardadas todavía.</p>:<div className="table-wrap"><table className="data-table"><thead><tr><th>Establecimiento</th><th>Área</th><th>Superficie</th><th>FR antes</th><th>FR después</th><th>Reducción</th><th>Acción</th></tr></thead><tbody>{rows.slice(0,5).map(r=><tr key={r.id}><td>{r.establishment}</td><td>{r.area}</td><td>{r.surface}</td><td>{r.fr_before.toFixed(3)}%</td><td>{r.fr_after.toFixed(3)}%</td><td>{r.reduction===null?"No calculable":`${r.reduction.toFixed(2)}%`}</td><td><Link className="btn btn-secondary btn-small" to={`/historial/${r.id}`}>Ver detalle</Link></td></tr>)}</tbody></table></div>}
  </div>
 </section>
}
