import { useCallback, useEffect, useState } from "react";
import { CheckCircle2, Copy, ExternalLink, Loader2, Unplug } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { conexiones, type ConexionIA } from "../api";

export type EleccionIA = "prueba" | string;

type Props = {
  valor: EleccionIA;
  onElegir: (v: EleccionIA) => void;
  disabled?: boolean;
};

const RIESGO: Record<string, string> = {
  bajo: "Riesgo bajo",
  medio: "Riesgo medio",
  alto: "Riesgo alto",
};

export default function ConectarIA({ valor, onElegir, disabled }: Props) {
  const [lista, setLista] = useState<ConexionIA[]>([]);
  const [error, setError] = useState("");
  const [cargando, setCargando] = useState(true);
  const [modal, setModal] = useState<{
    id: string;
    url: string;
    codigo?: string;
    pide_codigo?: boolean;
  } | null>(null);
  const [codigoPegado, setCodigoPegado] = useState("");
  const [esperando, setEsperando] = useState(false);

  const refrescar = useCallback(async () => {
    try {
      const data = await conexiones.listar();
      setLista(data);
      setError("");
    } catch (e) {
      setError(e instanceof Error ? e.message : "No se pudieron listar las conexiones");
    } finally {
      setCargando(false);
    }
  }, []);

  useEffect(() => {
    void refrescar();
  }, [refrescar]);

  useEffect(() => {
    if (!modal || !esperando) return;
    let vivos = true;
    const t = window.setInterval(async () => {
      try {
        const { estado } = await conexiones.estado(modal.id);
        if (!vivos) return;
        if (estado === "conectado") {
          setEsperando(false);
          setModal(null);
          await refrescar();
          onElegir(modal.id);
        }
      } catch {
        /* el poll sigue */
      }
    }, 2000);
    const to = window.setTimeout(() => {
      setEsperando(false);
      setError("Se agotó el tiempo de espera del login. Inténtalo de nuevo.");
      setModal(null);
    }, 10 * 60 * 1000);
    return () => {
      vivos = false;
      window.clearInterval(t);
      window.clearTimeout(to);
    };
  }, [modal, esperando, onElegir, refrescar]);

  async function conectar(id: string) {
    setError("");
    try {
      const r = await conexiones.iniciar(id);
      setCodigoPegado("");
      setModal({ id, ...r });
      setEsperando(true);
    } catch (e) {
      setError(e instanceof Error ? e.message : "No se pudo iniciar el login");
    }
  }

  async function desconectar(id: string) {
    setError("");
    try {
      await conexiones.borrar(id);
      if (valor === id) onElegir("prueba");
      await refrescar();
    } catch (e) {
      setError(e instanceof Error ? e.message : "No se pudo desconectar");
    }
  }

  async function enviarCodigo() {
    if (!modal || !codigoPegado.trim()) return;
    try {
      await conexiones.codigo(modal.id, codigoPegado.trim());
    } catch (e) {
      setError(e instanceof Error ? e.message : "No se pudo enviar el código");
    }
  }

  function copiar(texto: string) {
    void navigator.clipboard?.writeText(texto);
  }

  return (
    <fieldset className="min-w-0 space-y-3" disabled={disabled}>
      <legend className="mb-1 text-xs font-medium text-muted-foreground">Usar IA</legend>
      <p className="text-xs leading-relaxed text-muted-foreground">
        Cada persona conecta <strong>su propia</strong> suscripción: prioriza <strong>Cursor</strong> (la más completa),
        o ChatGPT / Gemini. Claude no admite login de terceros. Si falla la CLI, sigue en modo de prueba.
      </p>

      <div className="grid gap-2">
        <label className={`flex cursor-pointer items-start gap-3 rounded-xl border p-3 transition-colors ${valor === "prueba" ? "border-primary bg-primary/5" : "border-border hover:bg-muted/40"}`}>
          <input className="mt-1" type="radio" name="ia" checked={valor === "prueba"} onChange={() => onElegir("prueba")} />
          <span>
            <span className="block text-sm font-medium">Modo de prueba</span>
            <span className="text-xs text-muted-foreground">Sin suscripción. Respaldo determinista (recomendado si el servidor está dormido).</span>
          </span>
        </label>

        {cargando && <p className="text-xs text-muted-foreground">Cargando proveedores…</p>}

        {lista.map((p) => (
          <div key={p.id} className={`rounded-xl border p-3 ${valor === p.id ? "border-primary bg-primary/5" : "border-border"}`}>
            <div className="flex flex-wrap items-start justify-between gap-2">
              <label className="flex min-w-0 flex-1 cursor-pointer items-start gap-3">
                <input
                  className="mt-1"
                  type="radio"
                  name="ia"
                  checked={valor === p.id}
                  disabled={Boolean(p.proximamente) || (!p.conectado && !p.disponible)}
                  onChange={() => {
                    if (p.conectado) onElegir(p.id);
                  }}
                />
                <span className="min-w-0">
                  <span className="flex flex-wrap items-center gap-2">
                    <span className="text-sm font-medium">{p.nombre}</span>
                    <Badge variant="outline" className="text-[10px]">{RIESGO[p.riesgo] ?? p.riesgo}</Badge>
                    {p.conectado && (
                      <span className="inline-flex items-center gap-1 text-xs text-emerald-700">
                        <CheckCircle2 className="size-3.5" aria-hidden /> Conectado
                      </span>
                    )}
                    {p.proximamente && <Badge variant="outline">Próximamente</Badge>}
                    {p.modo_equipo && <Badge variant="outline">Cuenta del equipo</Badge>}
                  </span>
                  {p.aviso && <span className="mt-1 block text-xs leading-relaxed text-muted-foreground">{p.aviso}</span>}
                  {!p.disponible && !p.proximamente && (
                    <span className="mt-1 block text-xs text-amber-700">CLI no instalada en este servidor (hace falta redesplegar el backend).</span>
                  )}
                </span>
              </label>
              <div className="flex shrink-0 gap-1.5">
                {!p.proximamente && !p.conectado && p.login_publico !== false && (
                  <Button type="button" size="sm" variant="outline" disabled={!p.disponible || disabled} onClick={() => void conectar(p.id)}>
                    Conectar
                  </Button>
                )}
                {!p.proximamente && p.conectado && !p.modo_equipo && (
                  <Button type="button" size="sm" variant="ghost" disabled={disabled} onClick={() => void desconectar(p.id)} aria-label={`Desconectar ${p.nombre}`}>
                    <Unplug className="size-3.5" aria-hidden />
                  </Button>
                )}
              </div>
            </div>
          </div>
        ))}
      </div>

      {error && <p role="alert" className="rounded-lg border border-destructive/30 bg-destructive/5 p-2 text-xs text-destructive">{error}</p>}

      {modal && (
        <div className="fixed inset-0 z-50 flex items-end justify-center bg-black/40 p-4 sm:items-center" role="dialog" aria-modal="true" aria-labelledby="login-ia-titulo">
          <Card className="w-full max-w-md gap-0 p-5 shadow-lg">
            <h2 id="login-ia-titulo" className="text-base font-semibold">Conectar {lista.find((x) => x.id === modal.id)?.nombre ?? modal.id}</h2>
            <p className="mt-2 text-sm text-muted-foreground">Abre el enlace, autoriza con una cuenta del equipo y espera a que aparezca «Conectado».</p>
            <div className="mt-4 flex flex-col gap-2">
              <a
                href={modal.url}
                target="_blank"
                rel="noreferrer"
                className="inline-flex h-9 w-full items-center justify-center gap-2 rounded-lg bg-primary px-4 text-sm font-medium text-primary-foreground"
              >
                Abrir autorización <ExternalLink className="size-4" aria-hidden />
              </a>
              {modal.codigo && (
                <div className="flex items-center justify-between gap-2 rounded-lg border border-border bg-muted/40 px-3 py-2">
                  <code className="text-lg font-semibold tracking-widest">{modal.codigo}</code>
                  <Button type="button" size="sm" variant="outline" onClick={() => copiar(modal.codigo!)}>
                    <Copy className="size-3.5" aria-hidden /> Copiar
                  </Button>
                </div>
              )}
              {modal.pide_codigo && (
                <div className="space-y-2">
                  <label className="text-xs font-medium" htmlFor="codigo-ia">Si te pide un código, pégalo aquí</label>
                  <div className="flex gap-2">
                    <input
                      id="codigo-ia"
                      className="min-w-0 flex-1 rounded-lg border border-input bg-background px-3 py-2 text-sm"
                      value={codigoPegado}
                      onChange={(e) => setCodigoPegado(e.target.value)}
                      placeholder="Código"
                      autoComplete="one-time-code"
                    />
                    <Button type="button" onClick={() => void enviarCodigo()} disabled={!codigoPegado.trim()}>
                      Enviar
                    </Button>
                  </div>
                </div>
              )}
            </div>
            <p className="mt-4 flex items-center gap-2 text-xs text-muted-foreground">
              <Loader2 className="size-3.5 animate-spin" aria-hidden /> Esperando autorización…
            </p>
            <div className="mt-4 flex justify-end">
              <Button
                type="button"
                variant="ghost"
                onClick={() => {
                  setModal(null);
                  setEsperando(false);
                }}
              >
                Cancelar
              </Button>
            </div>
          </Card>
        </div>
      )}
    </fieldset>
  );
}
