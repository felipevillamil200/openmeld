import {useEffect, useState} from "react";
import {createPortal} from "react-dom";
import {ArrowLeft, ArrowUpRight, Check, Copy, Download, Star, Workflow} from "lucide-react";
import ConectarIA from "./ConectarIA";
import {api, type Proyecto, type RolIA, type MotorRol} from "../api";

function GitHubIcon(){
  return <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true" className="om-orq-gh-icon">
    <path d="M12 .5a11.5 11.5 0 0 0-3.64 22.41c.58.1.79-.25.79-.56v-2c-3.2.7-3.88-1.54-3.88-1.54-.52-1.33-1.28-1.69-1.28-1.69-1.05-.72.08-.7.08-.7 1.16.08 1.77 1.19 1.77 1.19 1.03 1.77 2.7 1.26 3.36.96.1-.75.4-1.26.73-1.55-2.56-.29-5.25-1.28-5.25-5.7 0-1.26.45-2.29 1.19-3.1-.12-.29-.52-1.46.11-3.05 0 0 .97-.31 3.16 1.18a10.9 10.9 0 0 1 5.76 0c2.19-1.49 3.16-1.18 3.16-1.18.63 1.59.23 2.76.11 3.05.74.81 1.19 1.84 1.19 3.1 0 4.43-2.69 5.41-5.26 5.69.41.36.78 1.06.78 2.14v3.17c0 .31.21.67.8.56A11.5 11.5 0 0 0 12 .5Z"/>
  </svg>;
}

const DESTINOS_EXTERNOS=[
  {id:"Deska",icon:"https://www.google.com/s2/favicons?domain=deska.dev&sz=64"},
  {id:"Orca",icon:"https://www.google.com/s2/favicons?domain=orca.dev&sz=64"},
  {id:"T3",icon:"https://www.google.com/s2/favicons?domain=t3.codes&sz=64"},
] as const;

const ROLES: {id:RolIA;titulo:string;detalle:string}[]=[
  {id:"orquestador",titulo:"Orquestador",detalle:"Coordina el plan y sus riesgos"},
  {id:"planificador",titulo:"Planificador",detalle:"Define cómo reutilizar los componentes"},
  {id:"ejecutores",titulo:"Ejecutores",detalle:"Adaptan y conectan el código"},
  {id:"validador",titulo:"Validador",detalle:"Interpreta las pruebas reales"},
];

function preferenciasLocales(id:string){
  try{
    const raw=localStorage.getItem(`openmeld:orquestacion:${id}`);
    if(!raw)return null;
    const datos=JSON.parse(raw) as {modo?:"auto"|"manual";roles?:Partial<Record<RolIA,MotorRol>>};
    return datos && typeof datos === "object" ? datos : null;
  }catch{return null;}
}

function promptExterno(proyecto:Proyecto,destino:string){
  const fuentes=new Map((proyecto.candidatos??[]).map(c=>[c.repo,c]));
  const repos=(proyecto.seleccion??[]).map((repo,i)=>{
    const c=fuentes.get(repo);
    return [
      `### ${i===0?"Base principal":"Componente"}: ${repo}`,
      `- Commit: ${c?.commit??"Verificar antes de usar"}`,
      `- Licencia: ${c?.licencia??"No indicada"}`,
      `- Calificación OpenMeld: ${c?.calificacion?.puntos??"pendiente"}/100`,
      `- Seguridad: ${c?.seguridad?.estado??"pendiente"}`,
    ].join("\\n");
  }).join("\\n\\n");
  return `# Prompt de orquestación — ${destino}

Actúa como orquestador de software para construir una aplicación a partir de una idea y de las fuentes autorizadas que aparecen abajo.

## Objetivo
${proyecto.descripcion}

## Requisitos confirmados
${JSON.stringify(proyecto.requisitos??{},null,2)}

## Fuentes autorizadas por el usuario
${repos}

## Reglas
- Usa únicamente las fuentes listadas; no agregues repositorios nuevos.
- Conserva las licencias y atribuye cada reutilización.
- No uses fuentes bloqueadas ni ejecutes código de terceros sin revisarlo.
- Verifica el commit antes de integrar.
- Explica qué fuente aporta cada componente y qué código propio será necesario.
- Presenta el plan antes de modificar archivos.

## Entregables
1. Plan por requisito.
2. Base y componentes con justificación.
3. Cambios por archivo.
4. Riesgos, licencias y dependencias.
5. Pruebas y criterios de aceptación.
6. Bloqueos o preguntas antes de escribir código.
`;
}

function descargarPrompt(contenido:string){
  const url=URL.createObjectURL(new Blob([contenido],{type:"text/markdown;charset=utf-8"}));
  const a=document.createElement("a");a.href=url;a.download="prompt-orquestacion.md";document.body.appendChild(a);a.click();a.remove();
  window.setTimeout(()=>URL.revokeObjectURL(url),1000);
}

export default function OrquestacionProyecto({proyecto,alCambiar,panel}:{proyecto:Proyecto;alCambiar:()=>void;panel?:HTMLDivElement|null}){
  const preferencias=preferenciasLocales(proyecto.id);
  const rolesIniciales=proyecto.roles_ia ?? preferencias?.roles ?? {};
  const modoInicial=proyecto.modo_orquestacion ?? preferencias?.modo ?? (Object.keys(rolesIniciales).length?"manual":"auto");
  const [modo,setModo]=useState<"auto"|"manual">(modoInicial);
  const [roles,setRoles]=useState<Partial<Record<RolIA,MotorRol>>>(rolesIniciales);
  const [editando,setEditando]=useState<RolIA|null>(null);
  const [ajuste,setAjuste]=useState("");
  const [ciclos,setCiclos]=useState<number|null>(proyecto.plan_integracion?.ciclos??null);
  const [sucio,setSucio]=useState(false);
  const [ocupado,setOcupado]=useState(false);
  const [error,setError]=useState("");
  const [ruta,setRuta]=useState<"decidir"|"openmeld"|"externa">("decidir");
  const [destino,setDestino]=useState("Deska");
  const [copiado,setCopiado]=useState(false);
  const [mostrarAyuda,setMostrarAyuda]=useState(false);
  const plan=proyecto.plan_integracion;
  const seleccion=proyecto.seleccion??[];
  const fuentes=new Map(proyecto.candidatos?.map(c=>[c.repo,c]));
  const permitidos=seleccion.filter(repo=>!fuentes.get(repo)?.bloqueo_seleccion);
  const principal={proveedor:proyecto.proveedor_ia??"",modelo:proyecto.modelo_ia??""};
  const incompleto=modo==="manual" && Object.values(roles).some(c=>!c.proveedor||!c.modelo);
  useEffect(()=>{
    if(ruta!=="openmeld")return;
    const preferencias={modo,roles};
    try{localStorage.setItem(`openmeld:orquestacion:${proyecto.id}`,JSON.stringify(preferencias));}catch{}
    void api.guardarRoles(proyecto.id,roles,modo).catch(()=>{});
  },[proyecto.id,roles,modo,ruta]);
  async function accion(fn:()=>Promise<unknown>){
    if(ocupado)return;
    setOcupado(true);setError("");
    try{await fn();alCambiar();}
    catch(e){setError((e as Error).message);}
    finally{setOcupado(false);}
  }
  function elegir(rol:RolIA,c:MotorRol){
    setRoles(prev=>({...prev,[rol]:c}));setSucio(true);
  }
  const tarjetaSeleccion=<div className="om-orq-box om-orq-seleccion">
      <h3>Repositorios seleccionados ({seleccion.length})</h3>
      <ul className="om-orq-repos">
        {seleccion.map((repo,i)=>{
          const c=fuentes.get(repo);
          const [autor,nombre]=repo.includes("/")?repo.split("/",2):["",repo];
          const href=c?.url||`https://github.com/${repo}`;
          const estrellas=typeof c?.estrellas==="number"?c.estrellas:null;
          const motivo=c?.bloqueo_seleccion||(c?.licencia_veredicto==="excluida"?"La licencia impide reutilizar el c\u00f3digo autom\u00e1ticamente.":c?.seguridad?.estado==="bloqueado"?"Hallazgo por resolver antes de reutilizar.":c?.seguridad?.estado==="pendiente"?"Diagn\u00f3stico pendiente; puedes continuar con el an\u00e1lisis.":"");
          return <li key={repo} className="om-orq-repo">
            <a className="om-orq-repo-link" href={href} target="_blank" rel="noopener noreferrer" title={`Abrir ${repo} en GitHub`}>
              <GitHubIcon/>
              <span className="om-orq-repo-nombre">{autor&&<span className="om-orq-repo-autor">{autor}/</span>}<strong>{nombre}</strong></span>
              <ArrowUpRight size={14} aria-hidden="true" className="om-orq-repo-ext"/>
            </a>
            <div className="om-orq-repo-meta">
              <span className={`om-orq-rol-pill${i===0?" is-base":""}`}>{i===0?"Base principal":"Componente"}</span>
              {estrellas!==null&&<span className="om-orq-repo-stars" title={`${estrellas.toLocaleString("es")} estrellas en GitHub`}><Star size={13} aria-hidden="true"/>{estrellas.toLocaleString("es")}</span>}
            </div>
            {motivo&&<small className="om-orq-repo-aviso">{motivo}</small>}
          </li>;
        })}
      </ul>
      <button type="button" className="om-btn-suave om-orq-cambiar" disabled={ocupado} onClick={()=>ruta==="decidir"?void accion(()=>api.seleccion(proyecto.id,permitidos)):setRuta("decidir")}><ArrowLeft size={15} aria-hidden="true"/> {ruta==="decidir"?"Cambiar selección":"Atrás"}</button>
      {ruta==="openmeld"&&<><p className="om-orq-ruta-activa">Ruta elegida: <strong>OpenMeld</strong> · paso 2 de 3</p><div className="om-orq-ruta-exito" role="status"><strong>¡Enhorabuena! OpenMeld recibió tu selección.</strong><span>La selección quedó entregada al plan de ensamblaje. Todavía no se ha modificado código.</span></div></>}
      {ruta==="externa"&&<>
        <p className="om-orq-ruta-activa">Ruta elegida: <strong>Orquestador externo</strong> · paso 1 de 2</p>
        <div className="om-orq-ruta-exito" role="status"><strong>¡Listo! OpenMeld terminó su parte.</strong><span>Tu selección quedó reflejada y el prompt está preparado para {destino}. El ensamblaje continúa en ese orquestador.</span><button type="button" className="om-ruta-ayuda-toggle" aria-expanded={mostrarAyuda} onClick={()=>setMostrarAyuda(v=>!v)}>{mostrarAyuda?"Ocultar sugerencia":"Mostrar más"}</button>{mostrarAyuda&&<p className="om-ruta-ayuda">Para continuar en {destino}, pega este prompt junto con el <strong>Informe</strong> y un pantallazo de los repositorios seleccionados. Así el orquestador tendrá el contexto, las fuentes autorizadas y la decisión que tomaste.</p>}</div>
      </>}
    </div>;
  const tarjetaRuta=<div className="om-orq-ruta-inline">
    <strong>¿Cómo quieres continuar?</strong>
    <p>Tu selección ya está reflejada en el panel derecho.</p>
    <button type="button" className="om-ruta-opcion is-primary" onClick={()=>setRuta("openmeld")}>OpenMeld organiza y ensambla <small>Ruta 1 de 3</small></button>
    <button type="button" className="om-ruta-opcion" onClick={()=>setRuta("externa")}>Usar otro orquestador <small>Ruta 1 de 2 · Prompt Markdown</small></button>
  </div>;
  const markdown=promptExterno(proyecto,destino);
  if(ruta==="decidir")return <section className="om-orq" aria-label="Elige la ruta de trabajo">
    <div className="om-orq-head"><Workflow size={22} aria-hidden="true"/><div><h2>Elige cómo continuar</h2><p>Este es el paso 1. Tu selección ya está lista; ahora decide quién prepara la orquestación.</p></div></div>
    <p className="om-nota">Tu selección queda visible en el panel derecho. Ahora elige cómo quieres continuar.</p>
    <p className="om-nota">Nada se instala ni se modifica en este paso.</p>
    {tarjetaRuta}
    {panel?createPortal(tarjetaSeleccion,panel):tarjetaSeleccion}
  </section>;
  if(ruta==="externa")return <section className="om-orq" aria-label="Prompt para otro orquestador">
    <div className="om-orq-head"><Workflow size={22} aria-hidden="true"/><div><h2>Prompt para otro orquestador</h2><p>Ruta externa · paso 1 de 2. Revísalo y cópialo o descárgalo; no se envía automáticamente.</p></div></div>
    <div className="om-ruta-externa-head"><div className="om-destino-picker" role="group" aria-label="Elige el orquestador de destino">
      <strong>Destino</strong>
      <div className="om-destino-opciones">
        {DESTINOS_EXTERNOS.map(item=><button type="button" key={item.id} className={destino===item.id?"is-active":""} aria-pressed={destino===item.id} onClick={()=>setDestino(item.id)}>
          <img src={item.icon} alt="" width="24" height="24"/>
          <span>{item.id}</span>
        </button>)}
      </div>
    </div></div>
    <textarea className="om-prompt-markdown" readOnly value={markdown} aria-label="Prompt Markdown generado"/>
    <div className="om-acciones">
      <button type="button" className="om-btn-suave" onClick={()=>{void navigator.clipboard.writeText(markdown);setCopiado(true);window.setTimeout(()=>setCopiado(false),1800);}}><Copy size={15}/>{copiado?"Copiado":"Copiar Markdown"}</button>
      <button type="button" className="om-ir-plan" onClick={()=>descargarPrompt(markdown)}><Download size={15}/>Descargar .md</button>
    </div>
    {panel?createPortal(tarjetaSeleccion,panel):tarjetaSeleccion}
  </section>;
  return <section className="om-orq" aria-label="Orquestación del proyecto">
    <div className="om-orq-head">
      <Workflow size={22} aria-hidden="true"/>
      <div><h2>Organiza la construcción</h2><p>Revisa cómo se utilizarán los repositorios que elegiste. Todavía no se instalará nada.</p></div>
    </div>
    {panel?createPortal(tarjetaSeleccion,panel):tarjetaSeleccion}
    <div className="om-orq-box">
      <h3>¿Cómo quieres que trabajen los agentes?</h3>
      <div role="group" aria-label="Modo de orquestación" className="om-orq-tabs">
        {(["auto","manual"] as const).map(v=><button type="button" key={v} disabled={ocupado} aria-pressed={modo===v} onClick={()=>{setModo(v);setEditando(null);setSucio(true);}}>{v==="auto"?"Automática":"Personalizada"}</button>)}
      </div>
      {modo==="auto"?<p className="om-nota">OpenMeld utiliza el modelo autorizado del proyecto ({principal.modelo||"sin modelo confirmado"}). Organiza, ejecuta y revisa las tareas por ti. No se conectarán otras cuentas.</p>:
        <div className="om-orq-roles">{ROLES.map(r=>{
          const c=roles[r.id]??principal;
          return <div key={r.id} className="om-orq-role">
            <div><strong>{r.titulo}</strong><p className="om-nota">{r.detalle}</p><p className="om-orq-model">{c.proveedor} · {c.modelo||"Elige un modelo"}</p></div>
            <button type="button" className="om-btn-suave" disabled={ocupado} aria-expanded={editando===r.id} onClick={()=>setEditando(editando===r.id?null:r.id)}>{editando===r.id?"Cerrar":"Cambiar"}</button>
            {editando===r.id && <div className="om-orq-picker">
              <ConectarIA valor={c.proveedor} modeloElegido={c.modelo||null} disabled={ocupado}
                onElegir={proveedor=>elegir(r.id,{proveedor,modelo:proveedor===c.proveedor?c.modelo:""})}
                onModelo={modelo=>{setSucio(true);setRoles(prev=>({...prev,[r.id]:{proveedor:prev[r.id]?.proveedor??c.proveedor,modelo:modelo??""}}));}}/>
              <button type="button" className="om-btn-suave" onClick={()=>{setRoles(prev=>{const copia={...prev};delete copia[r.id];return copia;});setSucio(true);setEditando(null);}}>Usar modelo principal</button>
            </div>}
          </div>
        })}</div>}
      <details><summary>Opciones de ejecución</summary>
        <label className="om-orq-check mt-2"><input type="checkbox" checked={ciclos!==null} disabled={ocupado} onChange={e=>{setCiclos(e.target.checked?3:null);setSucio(true);}}/> Limitar ciclos de revisión</label>
        {ciclos!==null && <label className="om-orq-adjust mt-2">Ciclos de revisión por tarea
          <input type="number" min={0} max={Number.MAX_SAFE_INTEGER} step={1} value={ciclos} disabled={ocupado} onChange={e=>{setCiclos(Math.max(0,Math.min(Number.MAX_SAFE_INTEGER,Math.trunc(Number(e.target.value)||0))));setSucio(true);}}/>
        </label>}
        <p className="om-nota">Sin límite fijo por defecto. Se detiene por presupuesto, pausa, repetición o bloqueo de la revisión.</p>
      </details>
      <p className="om-nota">Los cambios de archivos se realizan en orden para evitar conflictos. Las lecturas independientes pueden solaparse. Esta versión utiliza los roles internos de OpenMeld.</p>
      <p className="om-nota">Consumo acumulado: {((proyecto.uso?.entrada??0)+(proyecto.uso?.salida??0)).toLocaleString("es")} tokens. El consumo final depende del trabajo y el proveedor.</p>
    </div>
    {plan && <div className="om-orq-box">
      <h3>Plan de integración</h3>
      <p className="om-nota">{plan.propuesta.resumen}</p>
      {plan.propuesta.coordinacion && <p>{plan.propuesta.coordinacion.resumen}</p>}
      <p className="om-nota">{plan.alcance}</p>
      {plan.runtime?.perfil==="docker-general-v1" ? <div className="om-orq-box"><h4>Servicios Docker</h4><p className="om-nota">Entorno definido por los agentes y dimensionado según la capacidad de Docker de este equipo. Los recursos aprobados se mantienen al retomar.</p>
        <ul className="om-orq-details">{plan.runtime.contrato.servicios?.map(s=><li key={s.nombre}><strong>{s.nombre}</strong><p className="om-nota break-all">{s.imagen}</p>{s.recursos_build&&<p className="om-nota">Construcción: {s.recursos_build.cpus} CPU · {s.recursos_build.memoria_mib} MiB · {s.recursos_build.timeout_seg} s</p>}{s.recursos_runtime&&<p className="om-nota">Ejecución: {s.recursos_runtime.cpus} CPU · {s.recursos_runtime.memoria_mib} MiB · {s.recursos_runtime.timeout_seg} s</p>}</li>)}</ul>
        {plan.runtime.contrato.recursos_aux&&<p className="om-nota">Ayudantes de dependencias: {plan.runtime.contrato.recursos_aux.cpus} CPU · {plan.runtime.contrato.recursos_aux.memoria_mib} MiB · {plan.runtime.contrato.recursos_aux.timeout_seg} s</p>}
        {plan.runtime.contrato.aprovisionamiento?.map(p=><div key={p.servicio} className="om-orq-box">
          <h4>Dependencias · {p.servicio}</h4>
          {p.licencias_dinamicas?.length?<><p><strong>Resolución autónoma dentro de una política aprobada</strong></p><p className="om-nota">Al confirmar, autorizas incorporar nuevas identidades de dependencias en las declaraciones y registros indicados, únicamente si superan las auditorías y estas licencias. No autoriza nuevos repositorios, permisos ni registros.</p><p className="om-nota">Licencias admitidas: {p.licencias_dinamicas.join(", ")}</p></>:<p className="om-nota">Dependencias fijadas: {p.avisos?.map(a=>a.purl+" ("+a.licencia+")").join(", ")||"Sin identidades declaradas"}</p>}
          <p className="om-nota break-all">Registros autorizados: {p.registros.join(", ")}</p><p className="om-nota break-all">Declaraciones: {p.declaraciones.join(", ")}</p>{p.lock_artefactos&&<p className="om-nota break-all">Lock de artefactos e integridad SHA-256: {p.lock_artefactos}</p>}
          <details><summary>Comandos técnicos autorizados</summary><p className="om-nota break-all">Adquirir: {JSON.stringify(p.comando)}</p>{p.resolver&&<p className="om-nota break-all">Resolver: {JSON.stringify(p.resolver)}</p>}<p className="om-nota break-all">Verificar: {JSON.stringify(p.verificar)}</p></details>
        </div>)}
      </div> : plan.runtime?.perfil==="node-postgres-v1" ? <div className="om-orq-box"><h4>Aplicación local con PostgreSQL (experimental)</h4><p className="om-nota">Backend y base de datos en Docker Compose, con datos de prueba separados.</p></div> : plan.runtime && <div className="om-orq-box"><h4>Aplicación local con datos</h4><p className="om-nota">OpenMeld iniciará el panel y su API en un único enlace local. Los datos de prueba se separan de los datos de uso. Este perfil no incluye autenticación ni SSO: no introducir información sensible.</p><p className="om-nota">Registros: {Object.keys(plan.runtime.contrato.colecciones??{}).join(", ")}</p></div>}
      {!!plan.bloqueos.length && <div role="status" className="om-orq-warning"><strong>Antes de continuar</strong><ul>{plan.bloqueos.map((b,i)=><li key={i}>{b}</li>)}</ul></div>}
      <ul className="om-orq-list">
        {plan.componentes.map(c=><li key={c.repo}><span className="break-all">{c.repo}<small className="block text-muted-foreground">{c.licencia} · {c.commit.slice(0,12)}{c.estrategia==="fuente"?" · Fuente de reutilización (sin instalación)":""}</small></span><span className="text-xs">{c.seguridad.estado==="sin_hallazgos"?"Sin hallazgos":c.seguridad.estado==="con_avisos"?"Con advertencias de GuardDog":"Revisión pendiente o bloqueada"}</span></li>)}
      </ul>
      {!!plan.propuesta.cobertura.length && <details><summary>Cómo se cubrirán los requisitos</summary><ul className="om-orq-details">{plan.propuesta.cobertura.map((c,i)=><li key={i}><strong>{c.requisito}</strong><p>{c.enfoque}</p><small>{c.repos.join(", ")||"Sin base identificada"}</small></li>)}</ul></details>}
      {!!plan.propuesta.pendientes.length && <div><h4>Pendientes identificados</h4><ul className="om-orq-details">{plan.propuesta.pendientes.map((c,i)=><li key={i}>{c}</li>)}</ul></div>}
      {plan.historias && <div className="om-v2-historias">
        <h4>Lo que vamos a comprobar</h4>
        <p className="om-nota">Cada requisito tiene su propia revisión. Una prueba pendiente no cuenta como completada.</p>
        {plan.historias.map(h=><details key={h.id} className="om-v2-historia">
          <summary><span>{h.criterio}</span><span className="om-v2-estado">{h.comprobacion?"Prueba prevista":"Revisión necesaria"}</span></summary>
          <p>{h.enfoque}</p>
          {h.trasplante&&<details><summary>Contrato de trasplante ({h.trasplante.estado})</summary><p className="om-nota">Destinos autorizados: {h.trasplante.destinos.join(", ")||"sin cambios"}</p>{h.trasplante.fuentes.map(f=><div key={f.repo}><strong>{f.repo}</strong><p className="om-nota">{f.estrategia} · {f.mapa.archivos.length} archivos · {f.mapa.sin_resolver.length} referencias sin resolver</p><ul className="om-orq-details">{f.mapa.semillas.map(r=><li key={r}>{r}</li>)}{f.compatibilidad.map(d=><li key={d.paquete}>{d.paquete}: {d.estado} ({d.origen.join(", ")||"?"} → {d.destino.join(", ")||"no declarado"})</li>)}</ul></div>)}</details>}
            {h.delta_propio&&<p className="om-nota"><strong>Delta propio (SPARI):</strong> {h.delta_propio}</p>}
          {!!h.evidencias_reuso?.length&&<details><summary>Evidencias de reutilización</summary><ul className="om-orq-details">{h.evidencias_reuso.map(e=><li key={e.id}><a href={`https://github.com/${e.repo}/blob/${e.commit}/${e.ruta.split("/").map(encodeURIComponent).join("/")}`} target="_blank" rel="noreferrer">{e.repo}/{e.ruta}</a> <small>fragmento {e.desde}–{e.hasta}</small></li>)}</ul></details>}
          {!!h.trasplante?.activos?.length&&<details><summary>Activos donantes por autorizar ({h.trasplante.activos.length})</summary><ul className="om-orq-details">{h.trasplante.activos.map(a=><li key={a.destino}><strong className="break-all">{a.destino}</strong><p className="om-nota break-all">{a.repo}/{a.ruta} · {a.formato.toUpperCase()} · {a.bytes} bytes · {a.licencia}</p><p className="om-nota break-all">Commit: {a.commit} · SHA-256: {a.sha256}</p></li>)}</ul><p className="om-nota">Copia exacta del activo aprobado. La integración funcional se comprueba después.</p></details>}
          <p className="om-nota">{h.repos.length?`Reutiliza: ${h.repos.join(", ")}`:"Sin fuente confirmada"}</p>
          {h.comprobacion?.tipo==="recorrido" && <ol className="om-orq-details">{h.comprobacion.pasos?.map((p,i)=><li key={i}>{p.accion} · {p.nombre}{p.valor?" · "+p.valor:""}</li>)}</ol>}
          {h.comprobacion && h.comprobacion.tipo!=="recorrido" && <p className="om-nota">{h.comprobacion.tipo==="dato_persistente"?`Comprobar lectura, escritura y reinicio del registro «${h.comprobacion.coleccion}»`:h.comprobacion.tipo==="boton_y_texto"?`Pulsar «${h.comprobacion.boton}» y comprobar «${h.comprobacion.texto}»`:h.comprobacion.tipo==="comando"?`Ejecutar la entrada aprobada con argumentos ${JSON.stringify(h.comprobacion.argumentos??[])} y comprobar salida exacta: «${h.comprobacion.texto}»`:`Comprobar texto visible: «${h.comprobacion.texto}»`}</p>}
          {!!h.comprobacion?.archivos?.length&&<details><summary>Archivos de resultado esperados ({h.comprobacion.archivos.length})</summary><ul className="om-orq-details">{h.comprobacion.archivos.map(a=><li key={a.ruta}><strong className="break-all">{a.ruta}</strong>{a.sha256?<p className="om-nota break-all">SHA-256: {a.sha256}</p>:<pre className="whitespace-pre-wrap break-all text-xs">{a.texto}</pre>}</li>)}</ul></details>}
          <p className="om-nota">{h.archivos.length?`Archivos autorizados: ${h.archivos.join(", ")}`:"Sin cambios de archivo autorizados"}</p>
          {!!h.nuevos?.length && <p className="om-nota">Archivos nuevos por autorizar: {h.nuevos.join(", ")}</p>}
          {!!h.subtareas?.length && <ol className="om-orq-details">{h.subtareas.map((t,i)=><li key={i}><strong>{t.enfoque}</strong><small className="block text-muted-foreground">{t.fragmentos.map(f=>f.archivo+" ("+f.desde+"–"+f.hasta+")").join(", ")}</small></li>)}</ol>}
          {!!h.depende.length && <p className="om-nota">Depende de: {h.depende.join(", ")}</p>}
          <p className="om-nota">Ejecutor: {h.modelo.modelo}</p>
        </details>)}
      </div>}
      <details><summary>Tareas técnicas</summary><ol className="om-orq-details">{plan.tareas.map(t=><li key={t.id}>{t.titulo}<small className="block text-muted-foreground">{t.prueba}</small></li>)}</ol></details>
      {!!plan.criterios.length && <details><summary>Criterios de aceptación (por verificar)</summary><ul className="om-orq-details">{plan.criterios.map((c,i)=><li key={i}>{c}</li>)}</ul></details>}
      <label className="om-orq-adjust">¿Quieres ajustar el plan?
        <textarea rows={3} maxLength={2000} value={ajuste} disabled={ocupado} onChange={e=>{setAjuste(e.target.value);setSucio(true);}} placeholder="Describe lo que cambiarías…"/>
      </label>
    </div>}
    {(error||proyecto.error_plan) && <p role="alert" className="om-error">{error||proyecto.error_plan}</p>}
    <div className="om-acciones">
      <button type="button" className="om-preparar-plan" disabled={ocupado||incompleto} onClick={()=>void accion(()=>api.plan(proyecto.id,modo==="manual"?roles:{},ajuste,ciclos))}>{ocupado?"Enviando…":plan?"Actualizar plan":"Preparar plan de ensamblaje"}</button>
      {plan && <button type="button" className="om-chat-send" disabled={ocupado||sucio||!!plan.bloqueos.length||incompleto}
        onClick={()=>void accion(()=>api.confirmarPlan(proyecto.id,plan.version))}><Check size={16}/> Confirmar plan y construir</button>}

    </div>
  </section>
}
