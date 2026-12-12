// ClimaTec LATAM — shared by index.html and mapa.html.
const REPO_URL = "https://github.com/fcoliveira-utfpr/holdridge_latam";
// Earth Engine app (gee/app.js): set after publishing it (Apps → NEW APP); empty hides the links.
const APP_GEE = "";

function irPara(pagina) {
  const u = new URL(pagina, location.href); u.searchParams.set("lang", LANG); location.href = u.toString();
}
const fmt = (v, d = 1) => (v === null || v === undefined || v === "" || isNaN(v)) ? "—"
  : Number(v).toLocaleString(LOCALE[LANG], { minimumFractionDigits: d, maximumFractionDigits: d });
function iconesLucide() { if (typeof lucide !== "undefined") lucide.createIcons(); }

// legend helpers (dados/legendas.json, written by gee/make_legend.py)
function nomeZona(LEG, code) {
  const i = LEG.codes.indexOf(Number(code));
  return i >= 0 ? LEG.names[LANG][i] : String(code);
}
function corZona(LEG, code) {
  const i = LEG.codes.indexOf(Number(code));
  return i >= 0 ? "#" + LEG.colors[i] : "#cccccc";
}
function eixosZona(LEG, code) {
  code = Number(code);
  const i = LEG.codes.indexOf(code);
  return { regiao: Math.floor(code / 10) % 10, faixa: code % 10,
           termica: i >= 0 ? LEG.thermal[i] : null, umidade: i >= 0 ? LEG.humidity[i] : null };
}
