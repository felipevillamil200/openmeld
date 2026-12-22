import { useCallback, useEffect, useState } from "react";
import { CheckCircle2, CircleAlert, Loader2, RefreshCw, Wrench } from "lucide-react";
import { Button } from "@/components/ui/button";
import { conexiones, type ConexionClave, type ConexionIA, type MotorLLMLocal } from "../api";

type Estado = "comprobando" | "disponible" | "pendiente" | "error";

type Fila = {
  id: string;
  nombre: string;
  detalle: string;
  estado: Estado;
};

type Props = {
  onAutoSeleccionar?: (proveedor: string, modelo: string) => void;
};

const INICIAL: Fila[] = [
  { id: "api", nombre: "API keys", detalle: "Buscando una conexión guardada…", estado: "comprobando" },
  { id: "cli", nombre: "CLI del equipo", detalle: "Detectando herramientas instaladas…", estado: "comprobando" },
  { id: "local", nombre: "LLM local", detalle: "Detectando y activando motores locales…", estado: "comprobando" },
];

function diagnosticarApi(keys: ConexionClave[]): Fila {
  const conectada = keys.find((key) => key.conectado);
  return conectada
    ? { id: "api", nombre: "API keys", detalle: `Lista automáticamente · ${conectada.nombre}`, estado: "disponible" }
    : { id: "api", nombre: "API keys", detalle: "No hay una clave guardada. Se pedirá solo si no existe otra opción.", estado: "pendiente" };
}

function diagnosticarCli(clis: ConexionIA[]): Fila {
  const conectada = clis.find((cli) => cli.conectado && cli.disponible);
  const instalada = clis.find((cli) => cli.instalado);
  if (conectada) return { id: "cli", nombre: "CLI del equipo", detalle: `Lista automáticamente · ${conectada.nombre}`, estado: "disponible" };
  if (instalada) return { id: "cli", nombre: "CLI del equipo", detalle: "CLI detectada; la cuenta necesita autorización oficial.", estado: "pendiente" };
  return { id: "cli", nombre: "CLI del equipo", detalle: "No se detectó una CLI disponible.", estado: "pendiente" };
}

function diagnosticarLocal(motores: MotorLLMLocal[]): Fila {
  const activo = motores.find((motor) => motor.activo && motor.modelos.some((modelo) => modelo.disponible));
  const instalado = motores.find((motor) => motor.instalado);
  if (activo) return { id: "local", nombre: "LLM local", detalle: `Activo automáticamente · ${activo.nombre}`, estado: "disponible" };
  if (instalado) return { id: "local", nombre: "LLM local", detalle: "Motor detectado; se intentó iniciar automáticamente.", estado: "pendiente" };
  return { id: "local", nombre: "LLM local", detalle: "No se detectó Ollama ni LM Studio instalado.", estado: "pendiente" };
}

function IconoEstado({ estado }: { estado: Estado }) {
  if (estado === "comprobando") return <Loader2 className="size-4 animate-spin text-muted-foreground" aria-hidden="true" />;
  if (estado === "disponible") return <CheckCircle2 className="size-4 text-emerald-700 dark:text-emerald-400" aria-hidden="true" />;
  return <CircleAlert className="size-4 text-amber-600 dark:text-amber-400" aria-hidden="true" />;
}

export default function VerificacionComponentes({ onAutoSeleccionar }: Props) {
  const [filas, setFilas] = useState<Fila[]>(INICIAL);
  const [comprobando, setComprobando] = useState(true);
  const [reparando, setReparando] = useState(false);
  const [ultimoChequeo, setUltimoChequeo] = useState<number | null>(null);

  const verificar = useCallback(async () => {
    setComprobando(true);
    setReparando(false);
    setFilas(INICIAL);

    const [api, cli, localInicial] = await Promise.allSettled([
      conexiones.claves(),
      conexiones.listar(),
      conexiones.llmLocales(),
    ]);

    let motores: MotorLLMLocal[] = localInicial.status === "fulfilled" ? localInicial.value : [];
    const inactivo = motores.find((motor) => motor.instalado && !motor.activo);

    if (inactivo) {
      setReparando(true);
      try {
        const activado = await conexiones.activarLLMLocal(inactivo.id);
        if (activado && activado.id) motores = [activado, ...motores.filter((motor) => motor.id !== activado.id)];
      } catch {
        // Se informa como pendiente; no se bloquea el resto de la aplicación.
      } finally {
        setReparando(false);
      }
    }

    setFilas([
      api.status === "fulfilled" ? diagnosticarApi(api.value) : { id: "api", nombre: "API keys", detalle: "No se pudo consultar el almacenamiento local.", estado: "error" },
      cli.status === "fulfilled" ? diagnosticarCli(cli.value) : { id: "cli", nombre: "CLI del equipo", detalle: "No se pudo consultar el equipo.", estado: "error" },
      localInicial.status === "fulfilled" ? diagnosticarLocal(motores) : { id: "local", nombre: "LLM local", detalle: "No se pudo consultar el equipo.", estado: "error" },
    ]);

    if (api.status === "fulfilled") {
      const conectada = api.value.find((key) => key.conectado && key.modelo);
      if (conectada) onAutoSeleccionar?.(`api-${conectada.id}`, conectada.modelo!);
    }
    if (localInicial.status === "fulfilled") {
      const motor = motores.find((item) => item.activo && item.modelos.some((modelo) => modelo.disponible));
      const modelo = motor?.modelos.find((item) => item.disponible);
      if (motor && modelo) onAutoSeleccionar?.(motor.id, modelo.id);
    }

    setUltimoChequeo(Date.now());
    setComprobando(false);
  }, [onAutoSeleccionar]);

  useEffect(() => {
    void verificar();
  }, [verificar]);

  return (
    <section className="om-component-check rounded-2xl border border-border/80 bg-background/80 p-4" aria-label="Verificación y activación de componentes">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <h2 className="flex items-center gap-2 text-sm font-semibold"><Wrench className="size-4" aria-hidden="true" /> Preparación automática de IA</h2>
          <p className="mt-1 text-xs text-muted-foreground">
            Detectamos y activamos lo que ya existe en este equipo. No tienes que configurar nada para comprobarlo.
          </p>
        </div>
        <Button type="button" variant="outline" size="sm" className="rounded-full" onClick={() => void verificar()} disabled={comprobando}>
          <RefreshCw className={comprobando ? "size-3.5 animate-spin" : "size-3.5"} aria-hidden="true" />
          {comprobando ? "Preparando…" : "Reparar y verificar"}
        </Button>
      </div>
      <div className="mt-3 grid gap-2 sm:grid-cols-3">
        {filas.map((fila) => (
          <div key={fila.id} className="rounded-xl border border-border/70 px-3 py-2">
            <div className="flex items-center gap-2">
              <IconoEstado estado={fila.estado} />
              <span className="text-xs font-medium">{fila.nombre}</span>
            </div>
            <p className="mt-1 text-xs text-muted-foreground">{fila.detalle}</p>
          </div>
        ))}
      </div>
      <p className="mt-3 text-xs text-muted-foreground" role="status" aria-live="polite">
        {reparando ? "Encontramos un motor local instalado y estamos intentando iniciarlo…" : comprobando ? "Preparando automáticamente los componentes disponibles…" : ultimoChequeo ? `Comprobación terminada a las ${new Date(ultimoChequeo).toLocaleTimeString("es-CO", { hour: "2-digit", minute: "2-digit" })}. Las claves y cuentas que no existen no se pueden inventar; solo se solicitan si son necesarias.` : ""}
      </p>
    </section>
  );
}
