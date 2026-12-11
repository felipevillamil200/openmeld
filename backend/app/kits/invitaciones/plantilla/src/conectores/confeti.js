// Conector de catdad/canvas-confetti (ISC): confeti con los colores del evento al confirmar.
import confetti from "canvas-confetti";

export function alConfirmar(inv, resultado) {
  if (resultado.asistira) confetti({ particleCount: 140, spread: 80, origin: { y: 0.7 }, colors: inv.plantilla.colores });
}
