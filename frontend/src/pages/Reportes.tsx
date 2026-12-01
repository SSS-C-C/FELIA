import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { API_BASE, apiGet } from "../services/apiClient";

type Row={id:string;created_at:string;establishment:string;surface:string};

export default function Reportes(){
 const [rows,setRows]=useState<Row[]>([]);const [error,setError]=useState("");
 useEffect(()=>{apiGet<Row[]>("/evaluations").then(setRows).catch(e=>setError(e instanceof Error?e.message:"Error de conexión"))},[]);
 return <section><div className="page-heading"><div><h1 className="page-title">Reportes PDF</h1><p className="page-subtitle">Descarga reportes de evaluaciones guardadas.</p></div></div><div className="card" style={{padding:24}}>{error&&<p role="alert">{error}</p>}{!error&&rows.length===0&&<div className="action-grid"><p>Todavía no hay evaluaciones guardadas.</p><Link className="btn btn-primary" to="/nueva-evaluacion">Crear evaluación</Link></div>}
 {rows.length>0&&<div className="table-wrap"><table className="data-table"><thead><tr><th>Establecimiento</th><th>Superficie</th><th>Reporte</th></tr></thead><tbody>{rows.map(r=><tr key={r.id}><td>{r.establishment}</td><td>{r.surface}</td><td><a className="btn btn-secondary btn-small" href={`${API_BASE}/evaluations/${encodeURIComponent(r.id)}/pdf`}>Descargar PDF</a></td></tr>)}</tbody></table></div>}</div></section>}
