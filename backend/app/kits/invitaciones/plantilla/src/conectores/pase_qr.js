// Conector de soldair/node-qrcode (MIT): pase QR único para mostrar en la entrada.
import QRCode from "qrcode";

export async function alConfirmar(inv, resultado, caja) {
  if (!resultado.asistira) return;
  const img = document.createElement("img");
  img.alt = "Pase QR";
  img.src = await QRCode.toDataURL(`OPENMELD|${inv.slug}|${resultado.codigo}`, { margin: 1, width: 220 });
  const p = document.createElement("p");
  p.innerHTML = `Tu pase: <b>${resultado.codigo}</b>. Muéstralo en la entrada.`;
  caja.append(img, p);
}
