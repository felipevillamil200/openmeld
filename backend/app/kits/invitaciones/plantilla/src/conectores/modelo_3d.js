// Conector de google/model-viewer (Apache-2.0): pieza 3D animada en la portada.
// Si el modelo .glb no existe, se queda el fondo animado de la plantilla.
import "@google/model-viewer";

export async function portada(escena, inv) {
  const src = inv.plantilla.modelo;
  const r = await fetch(src, { method: "HEAD" }).catch(() => null);
  if (!r?.ok || (r.headers.get("content-type") ?? "").includes("text/html")) return;
  const mv = document.createElement("model-viewer");
  Object.entries({ src, alt: "Decoración 3D", autoplay: "", "auto-rotate": "", "camera-controls": "", "disable-zoom": "" })
    .forEach(([k, v]) => mv.setAttribute(k, v));
  escena.append(mv);
}
