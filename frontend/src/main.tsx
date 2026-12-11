import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { BrowserRouter, Route, Routes } from "react-router-dom";
import "./styles.css";
import Inicio from "./pages/Inicio";
import Proyecto from "./pages/Proyecto";

createRoot(document.getElementById("root")!).render(
  <StrictMode>
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Inicio />} />
        <Route path="/proyecto/:id" element={<Proyecto />} />
      </Routes>
    </BrowserRouter>
  </StrictMode>,
);
