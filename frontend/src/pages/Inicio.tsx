import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { api } from "../api";

const EJEMPLOS = [
  "Quiero la invitación para los XV de mi hermana Sofía, el 14 de febrero a las 7 pm en el Salón Jardín Real, Guadalajara. Tema: noche de estrellas, colores azul marino y dorado.",
  "Boda de Ana y Luis el 3 de mayo de 2027 a las 5:30 pm en la Hacienda San Gabriel, Tlaquepaque. Algo de jardín, con flores rosas y verde.",
  "Cumpleaños de Mateo, cumple 6, tema dinosaurios, el 20 de diciembre a las 4 pm en la Terraza Los Pinos, Zapopan.",
];

export default function Inicio() {
  const [texto, setTexto] = useState("");
  const [enviando, setEnviando] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const navegar = useNavigate();

  async function armar(e: React.FormEvent) {
    e.preventDefault();
    setEnviando(true);
    setError(null);
    try {
      const { id } = await api.crearProyecto(texto);
      const guardados = JSON.parse(localStorage.getItem("openmeld:proyectos") ?? "[]");
      localStorage.setItem("openmeld:proyectos", JSON.stringify([id, ...guardados].slice(0, 20)));
      navegar(`/proyecto/${id}`);
    } catch (err) {
      setError((err as Error).message);
      setEnviando(false);
    }
  }

  return (
    <main className="app inicio">
      <header className="marca">OpenMeld</header>
      <h1>Cuéntanos tu evento.<br />Nuestros agentes lo arman.</h1>
      <p className="lead">
        Invitación interactiva con confirmación de asistencia, recordatorios por WhatsApp y la lista lista
        para el salón. Armada con piezas de código abierto revisadas.
      </p>

      <form onSubmit={armar} className="tarjeta">
        <label htmlFor="desc">¿Qué celebras?</label>
        <textarea
          id="desc"
          value={texto}
          onChange={(e) => setTexto(e.target.value)}
          placeholder="Quién, qué celebran, cuándo, dónde y cómo te lo imaginas…"
          rows={5}
          minLength={10}
          required
        />
        <div className="ejemplos">
          {EJEMPLOS.map((ej, i) => (
            <button type="button" key={i} className="chip" onClick={() => setTexto(ej)}>
              {["XV años", "Boda", "Cumpleaños"][i]}
            </button>
          ))}
        </div>
        {error && <p className="error">{error}</p>}
        <button className="primario" disabled={enviando || texto.trim().length < 10}>
          {enviando ? "Llamando a los agentes…" : "Ármalo"}
        </button>
      </form>
    </main>
  );
}
