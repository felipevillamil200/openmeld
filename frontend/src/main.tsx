import { StrictMode, Suspense, lazy } from "react";
import { createRoot } from "react-dom/client";
import { BrowserRouter, Route, Routes } from "react-router-dom";
import "./styles.css";
import Inicio from "./pages/Inicio";
import Proyecto from "./pages/Proyecto";
import Panel from "./pages/Panel";

// La invitación carga el visor 3D (pesado): solo se descarga al abrir una invitación.
const Invitacion = lazy(() => import("./pages/Invitacion"));

createRoot(document.getElementById("root")!).render(
  <StrictMode>
    <BrowserRouter>
      <Suspense fallback={<main className="app"><p>Cargando…</p></main>}>
        <Routes>
          <Route path="/" element={<Inicio />} />
          <Route path="/proyecto/:id" element={<Proyecto />} />
          <Route path="/i/:slug" element={<Invitacion />} />
          <Route path="/panel/:id" element={<Panel />} />
        </Routes>
      </Suspense>
    </BrowserRouter>
  </StrictMode>,
);
