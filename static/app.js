const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const estado = { archivo: null, tab: "luminancia", ctrl: {}, umbralLum: 60 };
const T = { luminancia: "p-luminancia", mapa: "p-mapa", luminarias: "p-luminarias", pipeline: "p-pipeline" };
const fig = (src, t, d) => `<figure><img src="${src}" alt="${t}"><figcaption><b>${t}</b>${d ? " · " + d : ""}</figcaption></figure>`;
const cifra = (v, l) => `<div class="cifra"><b>${v}</b><span>${l}</span></div>`;

/* ---------- Carga de imagen ---------- */
function cargar(file) {
  if (!file) return;
  estado.archivo = file;
  const v = $("#vista"); v.src = URL.createObjectURL(file); v.hidden = false;
  $("#zona-texto").hidden = true; $("#aviso").hidden = true;
  ejecutar("luminancia");
  if (estado.tab !== "luminancia") ejecutar(estado.tab);
}
$("#archivo").onchange = e => cargar(e.target.files[0]);
const zona = $("#zona");
zona.ondragover = e => { e.preventDefault(); zona.classList.add("sobre"); };
zona.ondragleave = () => zona.classList.remove("sobre");
zona.ondrop = e => { e.preventDefault(); zona.classList.remove("sobre"); cargar(e.dataTransfer.files[0]); };
zona.onkeydown = e => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); $("#archivo").click(); } };
$("#btn-ejemplo").onclick = async () => cargar(new File([await (await fetch("/api/ejemplo")).blob()], "ejemplo.png", { type: "image/png" }));

/* ---------- Pestañas y controles ---------- */
$$(".tabs button").forEach(b => b.onclick = () => {
  estado.tab = b.dataset.tab;
  $$(".tabs button").forEach(x => x.setAttribute("aria-selected", x === b));
  Object.entries(T).forEach(([k, id]) => $("#" + id).hidden = k !== estado.tab);
  ejecutar(estado.tab);
});
let temporizador;
$$("[data-param]").forEach(el => {
  const out = el.closest("label").querySelector("output");
  const pintar = () => { if (out) out.textContent = el.value; };
  pintar();
  el.oninput = () => { pintar(); clearTimeout(temporizador); temporizador = setTimeout(() => ejecutar(estado.tab), 250); };
});

/* ---------- Llamada a la API ---------- */
async function ejecutar(tab) {
  if (!estado.archivo) { $("#" + T[tab] + " .res").innerHTML = '<p class="vacio">Carga una imagen para ver el resultado.</p>'; return; }
  const panel = $("#" + T[tab]), res = $(".res", panel);
  const fd = new FormData(); fd.append("imagen", estado.archivo);
  $$("[data-param]", panel).forEach(el => fd.append(el.dataset.param, el.value));
  estado.ctrl[tab]?.abort(); const c = (estado.ctrl[tab] = new AbortController());
  res.classList.add("cargando");
  try {
    const r = await fetch("/api/" + panel.dataset.api, { method: "POST", body: fd, signal: c.signal });
    const d = await r.json(); if (!r.ok) throw new Error(d.error || "Error en el servidor");
    $("#aviso").hidden = true; render[tab](d, res); res.classList.remove("cargando");
  } catch (e) {
    if (e.name === "AbortError") return;
    res.classList.remove("cargando"); $("#aviso").textContent = e.message; $("#aviso").hidden = false;
  }
}

/* ---------- Gráficas SVG ---------- */
function histSVG(h, umbral, media, linea) {
  const W = 640, H = 220, m = 28, max = Math.max(...h), n = h.length, bw = (W - 2 * m) / n;
  const X = v => m + v / 256 * (W - 2 * m);
  let g = `<svg class="hist" viewBox="0 0 ${W} ${H}" role="img" aria-label="Histograma de luminancia">`;
  if (linea) g += `<polyline fill="#2563eb33" stroke="#1d4ed8" points="${m},${H - m} ${h.map((v, i) => `${X(i)},${H - m - v / max * (H - 2 * m)}`).join(" ")} ${W - m},${H - m}"/>`;
  else h.forEach((v, i) => { const a = v / max * (H - 2 * m); g += `<rect x="${m + i * bw + 1}" y="${H - m - a}" width="${bw - 2}" height="${a}" fill="#2563eb"/>`; });
  if (umbral != null) g += `<line x1="${X(umbral)}" x2="${X(umbral)}" y1="8" y2="${H - m}" stroke="#b42318" stroke-dasharray="5 4" stroke-width="2"/><text x="${X(umbral) + 4}" y="18" font-size="12" fill="#b42318">τ = ${umbral}</text>`;
  if (media != null) g += `<line x1="${X(media)}" x2="${X(media)}" y1="8" y2="${H - m}" stroke="#15803d" stroke-width="2"/><text x="${X(media) + 4}" y="34" font-size="12" fill="#15803d">media ${media.toFixed(1)}</text>`;
  g += `<line x1="${m}" x2="${W - m}" y1="${H - m}" y2="${H - m}" stroke="#64748b"/><text x="${m}" y="${H - 8}" font-size="12" fill="#64748b">0</text><text x="${W - m - 18}" y="${H - 8}" font-size="12" fill="#64748b">255</text><text x="${W / 2 - 40}" y="${H - 8}" font-size="12" fill="#64748b">nivel de gris</text></svg>`;
  return g;
}

/* ---------- Render por pestaña ---------- */
function medidor(d) {
  estado.umbralLum = d.umbral;
  const h = $("#veredicto");
  h.textContent = d.mal_iluminada ? "Calle mal iluminada" : "Calle bien iluminada";
  h.className = d.mal_iluminada ? "mal" : "bien";
  $("#detalle").textContent = `Luminancia media de ${d.luminancia} sobre 255; ${d.pct_oscuros} % de los píxeles son oscuros (< 64).`;
  [["#t-media", d.luminancia], ["#t-umbral", d.umbral]].forEach(([s, v]) => { const t = $(s); t.hidden = false; t.style.left = v / 255 * 100 + "%"; });
}
const render = {
  luminancia(d, res) {
    medidor(d);
    res.innerHTML = `<div class="cifras">${cifra(d.luminancia, "luminancia promedio")}${cifra(d.pct_oscuros + " %", "píxeles oscuros")}${cifra(d.clasificacion, "clasificación")}${cifra(d.ancho + "×" + d.alto, "tamaño analizado")}</div>
      ${histSVG(d.hist32, d.umbral, d.luminancia)}
      <table><tr>${d.hist8.map((_, i) => `<th>${i * 32}–${i * 32 + 31}</th>`).join("")}</tr><tr>${d.hist8.map(v => `<td>${v.toLocaleString("es-MX")}</td>`).join("")}</tr></table>`;
  },
  mapa(d, res) {
    res.innerHTML = `<div class="cifras">${cifra(d.pct_deficit + " %", `bloques con déficit (${d.oscuros} de ${d.total})`)}${cifra(d.media, "luminancia media")}${cifra(d.filas + "×" + d.cols, "malla de bloques")}</div>
      <div class="imgs">${fig(d.mapa, "Mapa de calor", "cada celda es un bloque")}${fig(d.superpuesto, "Superpuesto", "sobre la foto")}</div>
      <div><div class="leyenda"></div><div class="ejes" style="max-width:420px;margin-top:4px"><span>0 oscuro</span><span>255 brillante</span></div></div>`;
  },
  luminarias(d, res) {
    res.innerHTML = `<div class="cifras">${cifra(d.detectadas, "luminarias detectadas")}${cifra(d.candidatas, "manchas brillantes encontradas")}</div>
      <div class="imgs">${fig(d.binaria, "Umbralización", "blanco = píxel más brillante que el umbral")}${fig(d.dibujo, "Detecciones", "recuadro verde por luminaria")}</div>
      ${d.lista.length ? `<details><summary>Ver coordenadas (${d.lista.length})</summary><table><tr><th>#</th><th>x</th><th>y</th><th>ancho</th><th>alto</th><th>área</th></tr>${d.lista.map(o => `<tr><td>${o.n}</td><td>${o.x}</td><td>${o.y}</td><td>${o.w}</td><td>${o.h}</td><td>${o.area}</td></tr>`).join("")}</table></details>` : '<p class="vacio">Sin detecciones. Baja el umbral o el área mínima, o usa una foto nocturna.</p>'}`;
  },
  pipeline(d, res) {
    const nombres = { mucha: "Mucha luz", poca: "Poca luz", sin: "Sin luz" };
    res.innerHTML = `<div class="cifras">${cifra(d.clasificacion, "clasificación final")}${cifra(nombres[d.caso], "caso de procesamiento aplicado")}</div>
      <div class="imgs">${d.pasos.map(p => fig(p.img, p.t, p.d)).join("")}</div>
      <dl class="desc">${d.descriptores.map(([k, v]) => `<div><dt>${k}</dt><dd>${v}</dd></div>`).join("")}</dl>
      ${histSVG(d.hist, null, null, true)}`;
  },
};
ejecutar(estado.tab);
