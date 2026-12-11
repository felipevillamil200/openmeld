// Conector de immich-app/immich (AGPL-3.0): álbum compartido en un servidor Immich propio.
// Immich es una aplicación completa, no una librería: se instala aparte (ver README, «Álbum de fotos»)
// y aquí solo se enlaza. Por su licencia, el Revisor solo la permite en uso personal.
export function seccion(contenedor, inv) {
  const div = document.createElement("div");
  div.className = "seccion";
  const url = inv.album_url;
  div.innerHTML = url
    ? `<h2>Álbum del evento</h2><p>Sube tus fotos aquí:</p><a href="${url}" target="_blank" rel="noreferrer">Abrir álbum</a>`
    : `<h2>Álbum del evento</h2><p>Pronto compartiremos el enlace para subir tus fotos.</p>`;
  contenedor.append(div);
}
