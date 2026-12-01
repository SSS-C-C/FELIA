import { useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { API_BASE, apiDelete, apiGet } from "../services/apiClient";

type RecordData={id:string;created_at:string;establishment:string;area:string;surface:string;fr_before:number;fr_after:number;reduction:number|null;data:{location:string;operator:string;notes:string;roi_pixels:number;threshold_used:number;color_space:string;channel:number|null;roi_method:string};image_urls:Record<string,string>};

export default function DetalleEvaluacion(){
 const navigate=useNavigate();const {id}=useParams();const [row,setRow]=useState<RecordData|null>(null);const [error,setError]=useState("");
 useEffect(()=>{if(id)apiGet<RecordData>(`/evaluations/${id}`).then(setRow).catch(e=>setError(e instanceof Error?e.message:"Error al abrir evaluación"))},[id]);
 async function remove(){if(!id||!window.confirm("¿Eliminar definitivamente esta evaluación y todas sus imágenes? Esta acción no se puede deshacer."))return;try{await apiDelete(`/evaluations/${id}`);navigate("/historial")}catch(e){setError(e instanceof Error?e.message:"No se pudo eliminar")}}
 return <section><div className="page-heading"><div><Link className="btn btn-secondary btn-small" to="/historial">← Volver al historial</Link><h1 className="page-title" style={{marginTop:10}}>Detalle de evaluación</h1></div>{row&&<div style={{display:"flex",gap:8,flexWrap:"wrap"}}><a className="btn btn-primary" href={`${API_BASE}/evaluations/${encodeURIComponent(row.id)}/pdf`}>Descargar PDF</a><button className="btn btn-secondary" type="button" onClick={()=>void remove()}>Eliminar evaluación</button></div>}</div>
 {error&&<p role="alert">{error}</p>}{!row&&!error&&<p>Cargando evaluación...</p>}
 {row&&<div className="card" style={{padding:24}}><h2>Evaluación guardada</h2><p><b>Establecimiento:</b> {row.establishment} · <b>Área:</b> {row.area} · <b>Superficie:</b> {row.surface}</p><p><b>Ubicación:</b> {row.data.location} · <b>Responsable:</b> {row.data.operator}</p><p><b>Observaciones:</b> {row.data.notes||"—"}</p><p><b>Antes:</b> {row.fr_before.toFixed(3)} % · <b>Después:</b> {row.fr_after.toFixed(3)} % · <b>Reducción relativa:</b> {row.reduction===null?"No calculable":`${row.reduction.toFixed(2)} %`}</p><p><b>Procesamiento:</b> {row.data.color_space}, ROI {row.data.roi_method}, umbral {row.data.threshold_used}, {row.data.roi_pixels} píxeles</p>
 <div className="smfr-standard-gallery">{(["before","after"] as const).map(stage=><section className="smfr-gallery-section" key={stage}><div className="smfr-gallery-title">{stage==="before"?"ANTES":"DESPUÉS"}</div><div className="smfr-standard-grid">{(["original","mask_png","overlay_png"] as const).map(kind=><figure className="smfr-thumb-card" key={kind}><figcaption>{kind==="original"?"Original":kind==="mask_png"?"Máscara":"Zonas detectadas"}</figcaption><div className="smfr-thumb-frame"><img src={row.image_urls[`${stage}_${kind}`]} alt={`${stage} ${kind}`}/></div></figure>)}</div></section>)}</div></div>}
 </section>
}
