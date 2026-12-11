import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { api, type Modo } from "../api";

const EJEMPLOS = [
  "Quiero la invitación para los XV de mi hermana Sofía, el 14 de febrero a las 7 pm en el Salón Jardín Real, Guadalajara. Tema: noche de estrellas, colores azul marino y dorado. Queremos un álbum para las fotos de los invitados.",
  "Boda de Ana y Luis el 3 de mayo de 2027 a las 5:30 pm en la Hacienda San Gabriel, Tlaquepaque. Algo de jardín, con flores rosas y verde.",
  "Cumpleaños de Mateo, cumple 6, tema dinosaurios, el 20 de diciembre a las 4 pm en la Terraza Los Pinos, Zapopan.",
];

export default function Inicio() {
  const [texto, setTexto] = useState("");
  const [modo, setModo] = useState<Modo>("comercial");
  const [enviando, setEnviando] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const navegar = useNavigate();

  async function armar(e: React.FormEvent) {
    e.preventDefault();
    setEnviando(true);
    setError(null);
    try {
      const { id } = await api.crearProyecto(texto, modo);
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
        Describe lo que necesitas. Los agentes buscan piezas de código abierto en GitHub, revisan sus
        licencias, tú apruebas cuáles usar y ellos las unen en un producto que funciona. Hoy arman
        invitaciones interactivas con confirmación de asistencia y recordatorios por WhatsApp.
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
        <fieldset className="modo">
          <legend>¿Para qué lo vas a usar?</legend>
          <label className={modo === "comercial" ? "activo" : ""}>
            <input type="radio" name="modo" checked={modo === "comercial"} onChange={() => setModo("comercial")} />
            <b>Uso comercial</b>
            <small>Lo vas a vender o cobrar: solo piezas con licencias que lo permiten.</small>
          </label>
          <label className={modo === "personal" ? "activo" : ""}>
            <input type="radio" name="modo" checked={modo === "personal"} onChange={() => setModo("personal")} />
            <b>Uso personal</b>
            <small>Solo para ti o tu familia: se permiten más piezas, con aviso.</small>
          </label>
        </fieldset>
        {error && <p className="error">{error}</p>}
        <button className="primario" disabled={enviando || texto.trim().length < 10}>
          {enviando ? "Llamando a los agentes…" : "Ármalo"}
        </button>
      </form>
    </main>
  );
}
