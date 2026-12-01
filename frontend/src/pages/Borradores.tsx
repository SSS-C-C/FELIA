import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { apiDelete, apiGet } from "../services/apiClient";

type DraftRow = { id:string; updated_at:string; step:number; form?:{ establishment?:string; area?:string; surface?:string; operator?:string; marker_color?:string } };

export default function Borradores(){
 const [items,setItems]=useState<DraftRow[]>([]);
 const [loading,setLoading]=useState(true);
 const [error,setError]=useState("");
 const [deleting,setDeleting]=useState<string|null>(null);
 async function load(){setLoading(true);setError("");try{setItems(await apiGet<DraftRow[]>("/drafts"))}catch(e){setError(e instanceof Error?e.message:"No fue posible consultar borradores")}finally{setLoading(false)}}
 useEffect(()=>{void load()},[]);
 async function remove(row:DraftRow){if(!window.confirm(`¿Eliminar el borrador de «${row.form?.surface||"Superficie sin especificar"}»? Esta operación no se puede deshacer.`))return;setDeleting(row.id);try{await apiDelete(`/drafts/${row.id}`);await load()}catch(e){setError(e instanceof Error?e.message:"No se pudo eliminar el borrador")}finally{setDeleting(null)}}
 return <section>
 <div className="page-heading"><div><h1 className="page-title">Mis borradores</h1><p className="page-subtitle">Evaluaciones incompletas · puedes abrirlas, modificarlas y terminarlas más adelante.</p></div><Link className="btn btn-primary" to="/nueva-evaluacion">+ Nueva evaluación</Link></div>
 {error&&<div className="demo-banner" role="alert"><b>No se pudieron cargar los borradores.</b> {error}<div className="action-grid" style={{marginTop:12}}><a className="btn btn-secondary" href="http://127.0.0.1:8011/api/drafts" target="_blank" rel="noreferrer">Verificar API de borradores</a></div></div>}
 <div className="card smfr-stage"><div className="card-header"><h2>Borradores guardados</h2><button className="btn btn-secondary" onClick={()=>void load()} disabled={loading}>Actualizar</button></div>
 {loading?<p>Cargando borradores...</p>:items.length===0?<p>No hay borradores guardados todavía. Comienza una evaluación y pulsa «Guardar borrador» en cualquier paso.</p>:<div className="table-wrap"><table className="data-table"><thead><tr><th>Establecimiento / área</th><th>Superficie</th><th>Responsable</th><th>Progreso</th><th>Acciones</th></tr></thead><tbody>{items.map(row=><tr key={row.id}><td>{row.form?.establishment||"—"}<small>{row.form?.area||"—"}</small></td><td>{row.form?.surface||"Sin definir"}</td><td>{row.form?.operator||"—"}</td><td>{["Datos","Antes","Después","Revisión","Resultado"][Math.min(Math.max(row.step,0),4)]}</td><td><div className="camera-actions"><Link className="btn btn-primary btn-small" to={`/nueva-evaluacion?draft=${encodeURIComponent(row.id)}`}>Abrir y editar</Link><button className="btn btn-secondary btn-small" disabled={deleting===row.id} onClick={()=>void remove(row)}>Eliminar</button></div></td></tr>)}</tbody></table></div>}
 </div><p className="method-note">Los borradores se guardan en la computadora donde corre el backend, no en el navegador.</p></section>
}
