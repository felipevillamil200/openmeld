import { useCallback, useEffect, useRef, useState, type FormEvent, type KeyboardEvent } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import { ArrowUp, Check, ChevronDown, LogIn, LogOut, MessageSquareText, Search, ShieldCheck, Square, Monitor, Terminal } from "lucide-react";
import { Button } from "@/components/ui/button";
import {
  InputGroup,
  InputGroupAddon,
  InputGroupTextarea,
} from "@/components/ui/input-group";
import { Separator } from "@/components/ui/separator";
import { API, api, conexiones } from "../api";
import HistorialProyectos from "@/components/HistorialProyectos";
import ConectarIA, { type EleccionIA, type EstadoDisponibleIA } from "@/components/ConectarIA";

import { SiteHeader, SiteFooter } from "@/components/SiteChrome";
import "./Inicio.css";

type GithubDevice = {
  device_code: string;
  user_code: string;
  verification_uri: string;
  interval: number;
  expiresAt: number;
  completando?: boolean;
  detalle?: string;
  error?: string;
};

function dispositivo(datos: Omit<GithubDevice, "expiresAt"> & {expires_in: number}): GithubDevice {
  return { device_code: datos.device_code, user_code: datos.user_code, verification_uri: datos.verification_uri,
    interval: Math.max(1, Number(datos.interval || 5)), expiresAt: Date.now() + Number(datos.expires_in || 900) * 1000,
    completando: datos.completando };
}

const EJEMPLOS = [
  "Quiero una tienda simple para SportZone, ropa y calzado deportivo.",
  "Un tablero para organizar tareas y prioridades.",
  "Un portafolio web para mostrar mis proyectos.",
];

export default function Inicio() {
  const borrador = useLocation().state as { descripcion?: string; proveedor?: string; modelo?: string | null; projectId?: string } | null;
  const proyectoEnCambio = typeof borrador?.projectId === "string" ? borrador.projectId : null;
  const [descripcion, setDescripcion] = useState(() => typeof borrador?.descripcion === "string" ? borrador.descripcion : "");
  // The backend registry is authoritative; no duplicated provider list.
  const [iaElegida, setIaElegida] = useState<EleccionIA>(typeof borrador?.proveedor === "string" && borrador.proveedor !== "prueba" && /^[a-z][a-z0-9-]{0,63}$/.test(borrador.proveedor) ? borrador.proveedor : "");
  const [modeloElegido, setModeloElegido] = useState<string | null>(iaElegida ? borrador?.modelo || null : null);
  // Un motor heredado del proyecto no cuenta como elección manual en esta pantalla.
  // La detección automática puede reemplazarlo si ya no está disponible.
  const seleccionManual = useRef(!!proyectoEnCambio);
  const [estadoIA, setEstadoIA] = useState<EstadoDisponibleIA>("comprobando");
  const elegirIA = useCallback((v: EleccionIA) => {
    seleccionManual.current = true;
    setIaElegida(v);
    setModeloElegido(null);
  }, []);
  const seleccionarDetectado = useCallback((proveedor: string, modelo: string) => {
    if (seleccionManual.current) return;
    setIaElegida(proveedor);
    setModeloElegido(modelo || null);
  }, []);
  const elegirModelo = useCallback((modelo: string | null) => {
    seleccionManual.current = true;
    setModeloElegido(modelo);
  }, []);
  const [spari,setSpari]=useState(true);
  const [trasplante,setTrasplante]=useState(true);
  const [presupuesto,setPresupuesto]=useState("");
  const [presupuestoAplicado, setPresupuestoAplicado] = useState<number | null>(null);
  const presupuestoRef = useRef<HTMLDetailsElement>(null);
  const presupuestoValido=presupuesto===""||(/^[0-9]+$/.test(presupuesto)&&Number.isSafeInteger(Number(presupuesto))&&Number(presupuesto)>0);
  const valorPresupuesto = presupuesto === "" ? null : Number(presupuesto);
  const presupuestoPendiente = !presupuestoValido || valorPresupuesto !== presupuestoAplicado;
  const resumenPresupuesto = presupuestoAplicado === null ? "Sin límite interno" : `${presupuestoAplicado.toLocaleString("es-CO")} tokens`;
  const [enviando, setEnviando] = useState(false);
  const [enviado, setEnviado] = useState(false);
  const [error, setError] = useState("");
  const [probandoIA, setProbandoIA] = useState(false);
  const [aplicandoMotor, setAplicandoMotor] = useState(false);
  const [motorAplicado, setMotorAplicado] = useState(false);
  const [authConsultada, setAuthConsultada] = useState(false);
  const [authError, setAuthError] = useState("");
  const [githubIniciando, setGithubIniciando] = useState(false);
  const [githubAuth, setGithubAuth] = useState<{autenticado:boolean; configurada:boolean; login?:string; avatar_url?:string}>({autenticado:false,configurada:false});
  const [githubDevice, setGithubDevice] = useState<GithubDevice | null>(null);
  const [githubRestante, setGithubRestante] = useState(0);
  const [codigoCopiado, setCodigoCopiado] = useState(false);
  const motorInicial = useRef({ proveedor: iaElegida, modelo: modeloElegido });
  const ultimaSolicitudMotor = useRef("");
  const [resultadoIA, setResultadoIA] = useState<{ proveedor:string; modelo:string; ok:boolean; texto:string } | null>(null);
  const pruebaActual = resultadoIA?.proveedor === iaElegida && resultadoIA?.modelo === modeloElegido ? resultadoIA : null;

  async function probarIA() {
    if (!iaElegida || !modeloElegido || probandoIA || enviando) return;
    const proveedor = iaElegida, modelo = modeloElegido;
    setResultadoIA(null);
    setProbandoIA(true);
    try {
      const r = await conexiones.probar(proveedor, modelo);
      if (!r.ok || r.modelo !== modelo) throw new Error("No se confirmó una respuesta del modelo elegido.");
      setResultadoIA({proveedor, modelo, ok:true, texto:"El modelo respondió correctamente."});
    } catch (e) {
      setResultadoIA({proveedor, modelo, ok:false, texto:e instanceof Error ? e.message : "No se pudo comprobar la conexión."});
    } finally {
      setProbandoIA(false);
    }
  }
  const ir = useNavigate();
  const formRef = useRef<HTMLFormElement>(null);
  const ideaLista = descripcion.trim().length >= 10;
  const iaLista = !!iaElegida && !!modeloElegido && estadoIA === "disponible";
  // A project is never usable anonymously: the same GitHub identity protects web, CLI and IDE access.
  const authBloquea = !authConsultada || !githubAuth.autenticado;
  const identidadIA = githubAuth.autenticado ? githubAuth.login || "github" : "local";
  const listo = ideaLista && iaLista && pruebaActual?.ok !== false && !presupuestoPendiente && !probandoIA && !authBloquea;

  useEffect(() => {
    let vigente = true;
    let revision = 0;
    let reintento: number | undefined;
    async function cargar() {
      window.clearTimeout(reintento);
      const turno = ++revision;
      try {
        const r = await fetch(`${API}/api/auth/github/me`, { credentials: "include", cache: "no-store" });
        if (!r.ok) throw new Error("No se pudo verificar la sesión");
        const data = await r.json();
        if (vigente && turno === revision) {
          setGithubAuth(data);
          setAuthConsultada(true);
          setAuthError("");
          if (data.autenticado) setGithubDevice(null);
        }
      } catch {
        if (vigente && turno === revision) {
          setAuthError("No se pudo comprobar la sesión. OpenMeld volverá a intentarlo.");
          reintento = window.setTimeout(cargar, 2500);
        }
      }
    }
    void cargar();
    window.addEventListener("openmeld:github-auth", cargar);
    window.addEventListener("focus", cargar);
    return () => {
      vigente = false;
      window.clearTimeout(reintento);
      window.removeEventListener("openmeld:github-auth", cargar);
      window.removeEventListener("focus", cargar);
    };
  }, []);

  // Never apply a detected model to an existing project without explicit choice.
  useEffect(() => {
    setEstadoIA("comprobando");
    setResultadoIA(null);
    seleccionManual.current = !!proyectoEnCambio;
    if (!proyectoEnCambio) {
      setIaElegida("");
      setModeloElegido(null);
    }
  }, [identidadIA, proyectoEnCambio]);

  useEffect(() => {
    const anterior = document.title;
    document.title = "OpenMeld";
    return () => {
      document.title = anterior;
    };
  }, []);

  useEffect(() => {
    if (!proyectoEnCambio || !iaLista || authBloquea || !seleccionManual.current) return;
    const inicial = motorInicial.current;
    if (inicial.proveedor === iaElegida && inicial.modelo === modeloElegido) return;
    const clave = `${iaElegida}:${modeloElegido}`;
    if (ultimaSolicitudMotor.current === clave) return;
    ultimaSolicitudMotor.current = clave;
    let vigente = true;
    setAplicandoMotor(true);
    setMotorAplicado(false);
    setError("");
    api.cambiarConexion(proyectoEnCambio, iaElegida, modeloElegido)
      .then(() => {
        if (!vigente) return;
        setAplicandoMotor(false);
        setMotorAplicado(true);
        window.setTimeout(() => ir(`/proyecto/${proyectoEnCambio}`), 450);
      })
      .catch((e) => {
        if (!vigente) return;
        ultimaSolicitudMotor.current = "";
        setAplicandoMotor(false);
        setError(e instanceof Error ? e.message : "No se pudo aplicar el nuevo motor al proyecto.");
      });
    return () => {
      vigente = false;
    };
  }, [proyectoEnCambio, iaElegida, modeloElegido, iaLista, authBloquea, ir]);

  function aplicarPresupuesto() {
    if (enviando || !presupuestoValido || !presupuestoPendiente) return;
    setPresupuestoAplicado(valorPresupuesto);
    const panel = presupuestoRef.current;
    if (panel) {
      panel.open = false;
      panel.querySelector("summary")?.focus();
    }
  }

  async function empezar(e?: FormEvent) {
    e?.preventDefault();
    if (proyectoEnCambio || authBloquea || aplicandoMotor || enviando || probandoIA || !ideaLista || presupuestoPendiente) return;
    if (!iaLista) { setError("Elige un motor de IA y un modelo disponibles antes de buscar soluciones."); return; }
    if (pruebaActual?.ok === false) { setError("La última prueba de IA falló. Prueba la conexión de nuevo o elige otro modelo."); return; }
    setEnviado(true);
    setEnviando(true);
    setError("");
    const t0 = performance.now();
    try {
      const conexion = iaElegida;
      const { id } = await api.crear(descripcion.trim(), conexion, modeloElegido, presupuestoAplicado, spari, spari && trasplante);
      // Hold Grok-like sent hero long enough to read (~600ms)
      await new Promise((r) => setTimeout(r, Math.max(0, 620 - (performance.now() - t0))));
      ir(`/proyecto/${id}`);
    } catch (err) {
      setError(err instanceof Error ? err.message : "No pudimos empezar. Intenta de nuevo.");
      setEnviando(false);
      setEnviado(false);
    }
  }

  useEffect(() => {
    if (!githubDevice) {
      setGithubRestante(0);
      setCodigoCopiado(false);
      return;
    }
    const actualizar = () => setGithubRestante(Math.max(0, Math.ceil((githubDevice.expiresAt - Date.now()) / 1000)));
    actualizar();
    const reloj = window.setInterval(actualizar, 1000);
    return () => window.clearInterval(reloj);
  }, [githubDevice]);

  async function copiarCodigo() {
    if (!githubDevice) return;
    try {
      await navigator.clipboard.writeText(githubDevice.user_code);
      setCodigoCopiado(true);
      window.setTimeout(() => setCodigoCopiado(false), 2200);
    } catch {
      setError("No se pudo copiar automáticamente. Selecciona el código y cópialo manualmente.");
    }
  }

  // Recover an unfinished authorization after a browser or backend reload.
  useEffect(() => {
    if (!authConsultada || githubAuth.autenticado || githubDevice || githubIniciando) return;
    let vigente = true;
    const abort = new AbortController();
    void fetch(`${API}/api/auth/github/pending`, { credentials: "include", cache: "no-store", signal: abort.signal })
      .then(r => r.ok ? r.json() : null)
      .then(datos => {
        if (vigente && datos?.estado === "pendiente" && datos.device_code && datos.expires_in > 0) {
          setGithubDevice(dispositivo(datos));
        }
      }).catch(() => undefined);
    return () => { vigente = false; abort.abort(); };
  }, [authConsultada, githubAuth.autenticado, githubDevice?.device_code, githubIniciando]);

  useEffect(() => {
    if (!githubDevice || githubDevice.error || githubDevice.expiresAt <= Date.now() || githubAuth.autenticado) return;
    const actual = githubDevice;
    let intervalo = actual.interval;
    let vigente = true;
    let timer: number | undefined;
    const abort = new AbortController();
    const mensaje = (detalle: string) => {
      if (vigente) setGithubDevice(d => d?.device_code === actual.device_code ? { ...d, detalle } : d);
    };
    const terminar = (error: string) => {
      if (vigente) setGithubDevice(d => d?.device_code === actual.device_code ? { ...d, error, expiresAt: Date.now() } : d);
    };
    const esperar = (segundos = intervalo) => {
      if (!vigente) return;
      if (Date.now() >= actual.expiresAt) {
        terminar("El código caducó. Genera uno nuevo.");
        return;
      }
      timer = window.setTimeout(sondear, segundos * 1000);
    };
    async function sondear() {
      if (!vigente) return;
      try {
        const r = await fetch(`${API}/api/auth/github/poll`, {
          method: "POST", credentials: "include", cache: "no-store", signal: abort.signal,
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ device_code: actual.device_code }),
        });
        if (!vigente) return;
        if (r.status === 429 || r.status >= 500) {
          mensaje("Intentando recuperar la autorización. No necesitas iniciar sesión de nuevo.");
          esperar(); return;
        }
        const datos = await r.json();
        if (!r.ok) {
          terminar(datos.detail || "GitHub no pudo completar la autorización.");
          return;
        }
        if (datos.estado === "pendiente") {
          intervalo = Math.max(1, Number(datos.interval || intervalo));
          mensaje(datos.detalle || "Esperando que autorices OpenMeld en GitHub.");
          esperar(); return;
        }
        if (!datos.autenticado) {
          mensaje("Verificando la autorización recibida…");
          esperar(); return;
        }
        // The same persisted attempt can reissue the cookie if the first response
        // was interrupted. Never claim login until the browser verifies /me.
        mensaje("GitHub autorizó OpenMeld. Guardando y comprobando tu sesión…");
        const me = await fetch(`${API}/api/auth/github/me`, {
          credentials: "include", cache: "no-store", signal: abort.signal,
        });
        const sesion = me.ok ? await me.json() : null;
        if (!vigente) return;
        if (sesion?.autenticado) {
          setGithubAuth(sesion);
          setAuthConsultada(true);
          setAuthError("");
          setGithubDevice(null);
          window.dispatchEvent(new Event("openmeld:github-auth"));
          return;
        }
        mensaje("GitHub ya autorizó. Estamos recuperando la sesión en este navegador…");
        esperar();
      } catch {
        if (vigente) {
          mensaje("Conexión interrumpida. Reintentando automáticamente.");
          esperar();
        }
      }
    }
    esperar(actual.completando ? 0 : intervalo);
    return () => { vigente = false; abort.abort(); window.clearTimeout(timer); };
  }, [githubDevice?.device_code, githubDevice?.expiresAt, githubAuth.autenticado]);

  async function iniciarGithub() {
    if (githubIniciando || (githubDevice && !githubDevice.error && githubDevice.expiresAt > Date.now())) return;
    setGithubIniciando(true);
    setError("");
    // Open synchronously to avoid browsers blocking a popup after async fetch.
    const popup = window.open("about:blank", "openmeld-github", "width=520,height=720");
    try {
      const inicio = await fetch(`${API}/api/auth/github/start`, { credentials: "include", cache: "no-store" });
      const datos = await inicio.json();
      if (!inicio.ok) throw new Error(datos.detail || "No se pudo iniciar la autorización con GitHub.");
      setGithubDevice(dispositivo(datos));
      if (popup) {
        popup.opener = null;
        popup.location.href = datos.verification_uri;
      }
    } catch (e) {
      popup?.close();
      setError(e instanceof Error ? e.message : "No se pudo iniciar sesión.");
    } finally {
      setGithubIniciando(false);
    }
  }

  function onKeyDown(ev: KeyboardEvent<HTMLTextAreaElement>) {
    if (ev.key === "Enter" && !ev.shiftKey) {
      ev.preventDefault();
      formRef.current?.requestSubmit();
    }
  }

  return (
    <div className="om-saas min-h-svh bg-background text-foreground">
      <SiteHeader />
      <main className="om-saas-main mx-auto flex w-full max-w-3xl flex-col px-4 pb-16 pt-10 sm:px-6 sm:pt-16">
        {!enviado ? (
          <>
            {!authBloquea && <details className="om-work-modes" open={false}>
              <summary aria-label="Mostrar las dos formas de trabajar con OpenMeld">
                <span>
                  <strong>Trabaja de dos maneras muy cómodas</strong>
                </span>
                <ChevronDown className="om-work-modes-chevron" aria-hidden="true" />
              </summary>
              <div className="om-work-modes-content" aria-labelledby="openmeld-modes-title">
                <h2 id="openmeld-modes-title">Elige cómo trabajar con OpenMeld</h2>
                <div className="om-work-modes-grid">
                  <div className="om-work-mode-card om-work-mode-card-selected" aria-current="page">
                    <Monitor aria-hidden="true"/><div><h3>Interfaz web</h3><p>Describe tu idea, elige repositorios y revisa cada etapa visualmente.</p><span className="om-work-mode-current">Estás aquí</span></div>
                  </div>
                  <Link to="/documentacion#uso-cli" className="om-work-mode-card">
                    <Terminal aria-hidden="true"/><div><h3>CLI para tu IDE o IA</h3><p>Desde Antigravity, Codex o cualquier IDE, consulta y continúa tus proyectos desde la terminal.</p><span>Ver cómo usarlo</span></div>
                  </Link>
                </div>
              </div>
            </details>}
            {!authBloquea && <HistorialProyectos key={identidadIA} />}
            {proyectoEnCambio && (
              <div className="rounded-xl border border-blue-200 bg-blue-50 px-4 py-3 text-left text-sm text-blue-950" role="status" aria-live="polite">
                <strong>Cambiar el motor de este proyecto</strong>
                <p className="mt-1 text-xs text-blue-800">
                  Elige otro motor y modelo. Se aplicará automáticamente a la etapa detenida; no se creará un proyecto nuevo.
                  {aplicandoMotor ? " Aplicando el cambio…" : motorAplicado ? " Cambio aplicado. Volviendo al proyecto…" : ""}
                </p>
              </div>
            )}
            <div className="om-enter space-y-3 text-center">
              <h1 className="text-balance text-[2rem] font-semibold tracking-tight sm:text-4xl md:text-[2.85rem] md:leading-[1.08]">
                ¿Qué quieres crear?
              </h1>
              <p className="mx-auto max-w-lg text-pretty text-sm text-muted-foreground sm:text-base">
                Describe tu idea con tus propias palabras. Primero aclaramos lo que necesitas y buscamos bases y componentes existentes; tú eliges qué reutilizar y te ayudamos a integrarlos y probarlos.
              </p>
            </div>

            {authError && <p role="status" className="mt-4 text-sm text-muted-foreground">{authError}</p>}
            {authConsultada && authBloquea && (
              <section className="om-login-gate" aria-labelledby="github-login-title">
                <div className="om-login-gate-icon"><LogIn aria-hidden="true" /></div>
                <div className="om-login-gate-copy">
                  <span className="om-login-gate-eyebrow">Acceso necesario</span>
                  <h2 id="github-login-title">Inicia sesión para usar OpenMeld</h2>
                  <p>El inicio de sesión con GitHub es obligatorio para la web, el CLI y cualquier IDE. Así tus proyectos quedan vinculados a tu identidad y la IA trabaja sobre el proyecto correcto.</p>
                  <button type="button" className="om-login-gate-button" onClick={() => void iniciarGithub()} disabled={githubIniciando || (!!githubDevice && githubRestante > 0)}>
                    <LogIn aria-hidden="true" />
                    {githubIniciando ? "Solicitando código…" : githubDevice && githubRestante > 0 ? "Esperando autorización…" : githubDevice ? "Generar nuevo código" : "Iniciar sesión con GitHub"}
                  </button>
                  {githubDevice && (
                    <div className="om-device-auth">
                      <p>Abre GitHub e introduce este código. OpenMeld esperará la confirmación; no cierres esta pestaña.</p>
                      <div className="om-device-code-row">
                        <code>{githubDevice.user_code}</code>
                        <button type="button" className="om-device-copy" onClick={() => void copiarCodigo()}>
                          {codigoCopiado ? "Copiado" : "Copiar código"}
                        </button>
                      </div>
                      <div className="om-device-meta">
                        <span>{githubRestante > 0 ? `Caduca en ${Math.floor(githubRestante / 60).toString().padStart(2, "0")}:${(githubRestante % 60).toString().padStart(2, "0")}` : "El código caducó"}</span>
                        <a href={githubDevice.verification_uri} target="_blank" rel="noreferrer">Abrir GitHub</a>
                      </div>
                      {githubDevice.detalle && !githubDevice.error && <p role="status" aria-live="polite">{githubDevice.detalle}</p>}
                      {githubDevice.error && <p role="alert" className="text-destructive">{githubDevice.error}</p>}
                    </div>
                  )}
                </div>
              </section>
            )}
            <form
              ref={formRef}
              onSubmit={empezar}
              className={`om-enter om-enter-delay mt-8 space-y-3 ${authBloquea ? "om-form-locked" : ""}`}
              aria-busy={enviando}
              aria-disabled={authBloquea}
            >
              <InputGroup
                className="om-composer rounded-[28px] border transition-[box-shadow] duration-300"
                data-live={listo ? "1" : undefined}
              >
                <InputGroupTextarea
                  value={descripcion}
                  onChange={(e) => setDescripcion(e.target.value)}
                  onKeyDown={onKeyDown}
                  placeholder="Cuéntanos qué quieres crear…"
                  disabled={enviando || authBloquea}
                  className="min-h-28 p-4 text-[15px] leading-relaxed"
                  aria-label="Describe tu idea"
                />
                <InputGroupAddon align="block-end" className="flex-wrap gap-2 px-3 pb-3">
                  <div className="flex min-w-0 flex-1 flex-wrap items-center gap-2">
                    <ConectarIA key={identidadIA} valor={iaElegida} onElegir={elegirIA} modeloElegido={modeloElegido} onModelo={elegirModelo} onAutoSeleccionar={proyectoEnCambio ? undefined : seleccionarDetectado} onDisponibilidad={setEstadoIA} deteccionActiva={!authBloquea} reutilizarCliNativas={githubAuth.autenticado} disabled={enviando || probandoIA || authBloquea} />
                  </div>
                  <div className="flex items-center gap-1.5">
                    <button
                      type="submit"
                      className="om-send"
                      data-ready={listo ? "1" : "0"}
                      data-busy={enviando ? "1" : "0"}
                      disabled={!listo || enviando || !!proyectoEnCambio || aplicandoMotor || authBloquea}
                      aria-label="Buscar soluciones"
                    >
                      {enviando ? (
                        <Square className="size-2.5 fill-current" aria-hidden="true" />
                      ) : (
                        <><span className="om-send-label">Buscar soluciones</span><ArrowUp className="size-4" strokeWidth={1.5} aria-hidden="true" /></>
                      )}
                    </button>
                  </div>
                </InputGroupAddon>
              </InputGroup>

              {iaLista && !authBloquea && <div className="rounded-xl border border-border px-3 py-2 text-xs">
                <div className="flex flex-wrap items-center gap-2">
                  <span className="flex-1 min-w-0 text-muted-foreground" role="status" aria-live="polite">
                    {probandoIA ? "Comprobando una respuesta real de tu IA…" : pruebaActual?.texto ?? "Conexión detectada. Puedes probar una respuesta antes de comenzar."}
                  </span>
                  <Button type="button" variant="outline" size="sm" disabled={probandoIA || enviando || authBloquea} onClick={probarIA}>
                    {probandoIA ? "Comprobando…" : pruebaActual ? "Probar de nuevo" : "Probar conexión"}
                  </Button>
                </div>
                <p className="mt-1 text-muted-foreground">La prueba opcional hace una llamada breve al modelo y puede usar cuota de tu proveedor. No crea un proyecto.</p>
              </div>}
              <p className="text-xs text-muted-foreground">{!authConsultada ? "Verificando sesión… " : !authBloquea && !iaLista && estadoIA !== "comprobando" ? "Conecta una IA para poder buscar soluciones. " : ""}Revisaremos las licencias de las bases que encontremos.</p>
              <label className="flex items-start gap-2 rounded-xl border border-border px-3 py-2 text-sm"><input type="checkbox" checked={spari} onChange={e=>setSpari(e.target.checked)} disabled={enviando || authBloquea} className="mt-1 accent-current"/><span>Reutilización inteligente (SPARI, experimental) <span className="text-xs font-medium text-muted-foreground">· Recomendado</span><span className="block text-xs text-muted-foreground">Recomendamos mantenerlo activo para aprovechar la reutilización inteligente. Desactívalo para usar el motor original.</span></span></label>
              <label className="flex items-start gap-2 rounded-xl border border-border px-3 py-2 text-sm"><input type="checkbox" checked={spari && trasplante} onChange={e=>setTrasplante(e.target.checked)} disabled={enviando || !spari} className="mt-1 accent-current"/><span>Trasplante de funcionalidades (experimental) <span className="text-xs font-medium text-muted-foreground">· Recomendado</span><span className="block text-xs text-muted-foreground">Analiza dependencias y vincula los cambios a un contrato revisable. Requiere SPARI.</span></span></label>
              <details ref={presupuestoRef} className="rounded-xl border border-border bg-background px-3 py-2 text-sm">
                <summary className="cursor-pointer rounded focus-visible:outline-2 focus-visible:outline-ring">
                  <span className="inline-flex max-w-full flex-wrap items-center gap-x-2 gap-y-1">
                    <span>Presupuesto de IA (opcional)</span>
                    <span className="inline-flex items-center gap-1 rounded-full bg-muted px-2 py-1 text-xs text-muted-foreground">
                      {!presupuestoPendiente && <Check className="size-3" aria-hidden="true"/>}
                      {presupuestoPendiente ? "Cambios sin aplicar" : resumenPresupuesto}
                    </span>
                  </span>
                  <span className="mt-1 block text-xs text-muted-foreground">Si no necesitas un tope de consumo, recomendamos dejarlo vacío. Se aplican las cuotas y posibles cargos de tu proveedor de IA.</span>
                </summary>
                <div className="mt-3 space-y-2">
                  <label className="block font-medium" htmlFor="presupuesto-inicio">Límite estimado de tokens del proyecto</label>
                  <div className="flex flex-wrap items-center gap-2">
                    <input id="presupuesto-inicio" className="min-w-0 flex-1 basis-40 rounded-md border bg-background px-3 py-2 focus-visible:outline-2 focus-visible:outline-ring" inputMode="numeric" value={presupuesto} onChange={e=>setPresupuesto(e.target.value)} placeholder="Sin límite interno" disabled={enviando || authBloquea} aria-invalid={!presupuestoValido} aria-describedby="presupuesto-ayuda presupuesto-estado" onKeyDown={e=>{if(e.key==="Enter"){e.preventDefault();aplicarPresupuesto();}}}/>
                    <Button type="button" size="lg" className="rounded-full" disabled={enviando || !presupuestoValido || !presupuestoPendiente} onClick={aplicarPresupuesto}>
                      Aplicar presupuesto
                    </Button>
                  </div>
                  <p id="presupuesto-ayuda" className="text-xs text-muted-foreground">Déjalo vacío para continuar sin límite interno. Esto no equivale a $0: el límite se mide en tokens estimados, no en dinero. El presupuesto se guarda al crear el proyecto.</p>
                  {!presupuestoValido && <p role="alert" className="text-xs text-destructive">Escribe un entero positivo o déjalo vacío.</p>}
                  <p id="presupuesto-estado" className="text-xs text-muted-foreground">{presupuestoPendiente ? "Aplica los cambios antes de buscar soluciones." : `Configurado para el nuevo proyecto: ${resumenPresupuesto}.`}</p>
                </div>
              </details>
              <p className="text-xs text-muted-foreground" role="status">{presupuestoPendiente ? "Aplica el presupuesto antes de crear el proyecto." : presupuestoAplicado !== null ? `Presupuesto aplicado: ${resumenPresupuesto}. Se guardará al crear el proyecto.` : ""}</p>
              {error && (
                <p
                  role="alert"
                  className="rounded-lg border border-destructive/30 bg-destructive/5 px-3 py-2 text-sm text-destructive"
                >
                  {error}
                </p>
              )}

              <div className="flex flex-wrap items-center justify-center gap-2 pt-1">
                {EJEMPLOS.map((t) => (
                  <Button
                    key={t}
                    type="button"
                    variant="outline"
                    size="sm"
                    className="om-chip-glass h-9 rounded-full text-xs font-medium"
                    disabled={enviando || authBloquea}
                    onClick={() => setDescripcion(t)}
                  >
                    {t}
                  </Button>
                ))}
              </div>
            </form>

            <p className="mt-4 text-center text-xs text-muted-foreground">Encuentra bases web de código abierto que se ajusten a tu idea.</p>
            <Separator className="my-12" />

            <section className="om-enter om-enter-delay-2 grid gap-4 sm:grid-cols-3">
              {[
                { t: "1. Describe", d: "Cuéntanos tu idea y responde unas preguntas.", Icon: MessageSquareText },
                { t: "2. Encuentra y elige", d: "Compara soluciones existentes y sus permisos. Tú eliges.", Icon: Search },
                { t: "3. Adapta y revisa", d: "Comprueba el resultado, sus pendientes y descarga cuando esté disponible.", Icon: ShieldCheck },
              ].map(({ t, d, Icon }) => (
                <div
                  key={t}
                  className="om-step-glass rounded-2xl p-4 transition-transform duration-300 hover:-translate-y-0.5"
                >
                  <Icon className="om-icon mb-3 text-foreground/80" strokeWidth={1.5} aria-hidden="true" />
                  <p className="text-sm font-semibold tracking-tight">{t}</p>
                  <p className="mt-1 text-sm text-muted-foreground">{d}</p>
                </div>
              ))}
            </section>
          </>
        ) : (
          <div className="om-sent-hero mx-auto w-full max-w-xl pt-8" aria-live="polite">
            <div className="om-sent-user">{descripcion.trim()}</div>
            <div className="om-sent-status">
              <span className="om-sent-dot" aria-hidden="true">
                <i />
              </span>
              Comprobando tu conexión y preparando tu proyecto…
            </div>
          </div>
        )}
      </main>
      {!enviado && <SiteFooter />}
    </div>
  );
}
