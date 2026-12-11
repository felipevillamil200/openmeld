import { useState } from "react";
import { Link } from "react-router-dom";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardDescription,
  CardFooter,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";

type Modalidad = "personal" | "comercial";

const EJEMPLOS = [
  {
    repo: "alim1496/simple-react-ecommerce",
    licencia: "MIT",
    estado: "Aprobada",
    resumen: "Base de tienda en línea con catálogo, detalle de producto y carrito.",
  },
  {
    repo: "openmeld/playwright-smoke-check",
    licencia: "Apache-2.0",
    estado: "Verificada",
    resumen: "Recorrido automático de navegador y captura antes de entregar el .zip.",
  },
];

export default function EjemploUI() {
  const [modalidad, setModalidad] = useState<Modalidad>("personal");

  return (
    <div className="min-h-screen bg-background text-foreground">
      <div className="mx-auto flex max-w-4xl flex-col gap-8 px-6 py-10">
        <header className="flex flex-wrap items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <span className="text-xl font-extrabold tracking-tight">OpenMeld</span>
            <Badge variant="secondary">shadcn/ui + Tailwind v4</Badge>
          </div>
          <Link to="/">
            <Button variant="outline" size="sm">
              Volver al inicio
            </Button>
          </Link>
        </header>

        <section className="space-y-4">
          <h1 className="text-3xl font-bold tracking-tight sm:text-4xl">
            Ejemplo visual con shadcn/ui
          </h1>
          <p className="max-w-2xl text-muted-foreground">
            Vista de referencia para construir pantallas consistentes en OpenMeld reutilizando
            componentes estándar sin tocar las rutas actuales del MVP.
          </p>

          <div className="inline-flex gap-2 rounded-full bg-muted p-1">
            <button
              type="button"
              onClick={() => setModalidad("personal")}
              className={`rounded-full px-4 py-1.5 text-sm font-medium transition-colors ${
                modalidad === "personal"
                  ? "bg-primary text-primary-foreground"
                  : "text-muted-foreground hover:text-foreground"
              }`}
            >
              Uso personal
            </button>
            <button
              type="button"
              onClick={() => setModalidad("comercial")}
              className={`rounded-full px-4 py-1.5 text-sm font-medium transition-colors ${
                modalidad === "comercial"
                  ? "bg-primary text-primary-foreground"
                  : "text-muted-foreground hover:text-foreground"
              }`}
            >
              Uso comercial
            </button>
          </div>
        </section>

        <section className="grid gap-4 sm:grid-cols-2">
          {EJEMPLOS.map((item) => (
            <Card key={item.repo}>
              <CardHeader>
                <div className="flex items-center justify-between gap-2">
                  <Badge variant="outline">{item.licencia}</Badge>
                  <Badge>{item.estado}</Badge>
                </div>
                <CardTitle className="pt-2 text-base">{item.repo}</CardTitle>
                <CardDescription>{item.resumen}</CardDescription>
              </CardHeader>
              <CardContent className="text-sm text-muted-foreground">
                Modalidad seleccionada:{" "}
                <span className="font-medium text-foreground">
                  {modalidad === "personal" ? "Herramienta interna" : "Producto con marca propia"}
                </span>
              </CardContent>
              <CardFooter className="gap-2">
                <Button size="sm">Seleccionar base</Button>
                <Button size="sm" variant="ghost">
                  Ver licencia
                </Button>
              </CardFooter>
            </Card>
          ))}
        </section>
      </div>
    </div>
  );
}
