import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { apiDelete, apiGet } from "../services/apiClient";

type Row={id:string;created_at:string;establishment:string;area:string;surface:string;fr_before:number;fr_after:number;reduction:number|null};

export default function Historial(){
 const [rows,setRows]=useState<Row[]>([]);const [q,setQ]=useState("");const [error,setError]=useState("");const [loading,setLoading]=useState(true);
 useEffect(()=>{apiGet<Row[]>("/evaluations").then(setRows).catch(e=>setError(e instanceof Error?e.message:"Error de conexión")).finally(()=>setLoading(false))},[]);
 async function remove(id:string){if(!window.confirm("¿Eliminar definitivamente esta evaluación y sus imágenes? Esta acción no se puede deshacer."))return;try{await apiDelete(`/evaluations/${id}`);setRows(old=>old.filter(r=>r.id!==id));setError("")}catch(e){setError(e instanceof Error?e.message:"No se pudo eliminar")}}
 const filtered=rows.filter(r=>Object.values(r).join(" ").toLowerCase().includes(q.toLowerCase()));
 return <section><div className="page-heading"><div><h1 className="page-title">Historial de evaluaciones</h1><p className="page-subtitle">Registros guardados localmente.</p></div><Link className="btn btn-primary" to="/nueva-evaluacion">+ Nueva evaluación</Link></div>
 <div className="card" style={{padding:20}}><input className="form-input" placeholder="Buscar establecimiento, superficie o ID" value={q} onChange={e=>setQ(e.target.value)}/>
 {loading&&<p>Cargando evaluaciones...</p>}{error&&<p role="alert">{error}</p>}
 {!loading&&!error&&filtered.length===0&&<p>No hay evaluaciones guardadas que coincidan con la búsqueda.</p>}
 {filtered.length>0&&<div className="table-wrap"><table className="data-table"><thead><tr><th>Establecimiento / área</th><th>Superficie</th><th>Antes</th><th>Después</th><th>Reducción</th><th>Acciones</th></tr></thead><tbody>{filtered.map(r=><tr key={r.id}><td>{r.establishment}<small>{r.area}</small></td><td>{r.surface}</td><td>{r.fr_before.toFixed(3)} %</td><td>{r.fr_after.toFixed(3)} %</td><td>{r.reduction===null?"No calculable":`${r.reduction.toFixed(2)} %`}</td><td><div className="camera-actions"><Link className="btn btn-secondary btn-small" to={`/historial/${r.id}`}>Ver detalle</Link><button type="button" className="btn btn-secondary btn-small" onClick={()=>void remove(r.id)}>Eliminar</button></div></td></tr>)}</tbody></table></div>}
 </div></section>
}
