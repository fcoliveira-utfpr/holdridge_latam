// ClimaTec LATAM — interface texts in Spanish (default), Portuguese and English.
// Elements with data-i18n="key" receive the text; data-i18n-html="key" receives HTML.
const I18N = {
  es: {
    app_subtitulo: "Zonas de vida de Holdridge · América Latina",
    m_inicio: "Inicio", m_mapa: "Mapa interactivo", m_atlas: "Atlas", m_app: "App Earth Engine", m_codigo: "Código y datos",
    hero_titulo: "Zonas de vida de Holdridge de la América Latina continental",
    hero_texto: "Clasificación completa de Holdridge (zona de vida, región latitudinal y piso altitudinal) a 1 km, para la normal 1991–2020 (CHELSA V2.1) y la normal 1961–1990, con la validación frente a estaciones, mapas nacionales y productos climáticos, y los cambios observados desde mediados del siglo XX. Explore por país y por unidad de primer nivel (estado, departamento, provincia, región).",
    card_zona: "Zona de vida completa: 251 combinaciones de zona, región y piso; colores por humedad (tono) y clase térmica (claridad).",
    card_ejes: "Los ejes por separado: región latitudinal, piso altitudinal, clase térmica y provincia de humedad.",
    card_cambio: "Qué zonas cambiaron entre 1961–1990 y 1991–2020, y en qué dirección: más cálida, más seca, más húmeda.",
    card_tend: "Tendencias 1981–2024 de la biotemperatura y de la precipitación, solo donde son significativas (FDR).",
    abrir_mapa: "Abrir mapa",
    cifras: "En números",
    cifra_area: "de km² clasificados", cifra_cambio: "del área cambió de zona (1961–90 → 1991–2020)",
    cifra_bt: "°C por década: biotemperatura 1981–2024", cifra_mc: "probabilidad media de mantener la zona",
    atlas_titulo: "Atlas", atlas_texto: "Mapas y gráficos continentales generados con los datos del proyecto. Haga clic en una figura para ampliarla.",
    figura: "Figura", cargando: "Cargando…", error_carga: "Error al cargar los datos", cerrar: "Cerrar",
    rodape: "Datos: CHELSA V2.1 (1991–2020), TerraClimate, CRU TS, ERA5-Land · Límites: GADM 4.1 · Cálculos: agrometeorologiapy · Código y datos: GitHub",
    // map page
    capa: "Capa", pais: "País", todos_paises: "Toda América Latina", unidad: "Unidad de primer nivel", todas_unidades: "Todas las unidades",
    opacidad: "Opacidad", leyenda: "Leyenda",
    ayuda: "Elija un país o una unidad, o haga clic en el mapa: verá la zona del punto (1961–1990 y 1991–2020) y el resumen de la unidad.",
    c_zona_1991_2020: "Zona de vida 1991–2020", c_zona_1961_1990: "Zona de vida 1961–1990", c_regiao: "Región latitudinal",
    c_faixa: "Piso altitudinal", c_termica: "Clase térmica", c_umidade: "Provincia de humedad",
    c_mudanca: "Cambio 1961–90 → 1991–2020", c_tend_btt: "Tendencia de la biotemperatura (°C/década)",
    c_tend_p: "Tendencia de la precipitación (%/década)", c_mc: "Probabilidad de mantener la zona (Monte Carlo)",
    c_velocidade: "Velocidad climática (km/década)",
    punto: "Punto", zona_91: "Zona 1991–2020", zona_61: "Zona 1961–1990", fuera: "Fuera del área clasificada",
    sin_cambio: "sin cambio", cambio: "cambió",
    area: "Área", zona_mayor: "Zona mayoritaria", del_area: "del área",
    bt: "Biotemperatura", btt: "Biotemperatura térmica", p_anual: "Precipitación anual", etp: "ETP de Holdridge", razao: "Razón ETP/P",
    elev: "Elevación (media; mín.–máx.)", cambio_zona: "Cambió de zona", mas_calida: "más cálida", mas_seca: "más seca", mas_humeda: "más húmeda",
    tend_bt: "Tendencia biotemperatura", sig_area: "del área con tendencia significativa", tend_p: "Tendencia precipitación",
    sig_menos: "significativamente menos lluvia", sig_mas: "significativamente más lluvia",
    mc: "Prob. de mantener la zona", vel: "Velocidad climática (mediana)",
    composicion: "Composición (% del área)", climograma: "Climograma (CHELSA 1991–2020)", precip: "Precipitación (mm)", temp: "Temperatura (°C)",
    csv: "Descargar CSV", abrir_app: "Ver series del punto en Earth Engine",
    meses: ["Ene","Feb","Mar","Abr","May","Jun","Jul","Ago","Sep","Oct","Nov","Dic"],
    fuente: "Mapa a ~3 km (moda de 1 km) en Web Mercator; el mapa a 1 km y las series del punto están en la app de Earth Engine.",
  },
  pt: {
    app_subtitulo: "Zonas de vida de Holdridge · América Latina",
    m_inicio: "Início", m_mapa: "Mapa interativo", m_atlas: "Atlas", m_app: "App Earth Engine", m_codigo: "Código e dados",
    hero_titulo: "Zonas de vida de Holdridge da América Latina continental",
    hero_texto: "Classificação completa de Holdridge (zona de vida, região latitudinal e faixa altitudinal) a 1 km, para a normal 1991–2020 (CHELSA V2.1) e a normal 1961–1990, com a validação contra estações, mapas nacionais e produtos climáticos, e as mudanças observadas desde meados do século XX. Explore por país e por unidade de primeiro nível (estado, departamento, província, região).",
    card_zona: "Zona de vida completa: 251 combinações de zona, região e faixa; cores por umidade (matiz) e classe térmica (claridade).",
    card_ejes: "Os eixos separados: região latitudinal, faixa altitudinal, classe térmica e província de umidade.",
    card_cambio: "Que zonas mudaram entre 1961–1990 e 1991–2020, e em que direção: mais quente, mais seca, mais úmida.",
    card_tend: "Tendências 1981–2024 da biotemperatura e da precipitação, só onde são significativas (FDR).",
    abrir_mapa: "Abrir mapa",
    cifras: "Em números",
    cifra_area: "de km² classificados", cifra_cambio: "da área mudou de zona (1961–90 → 1991–2020)",
    cifra_bt: "°C por década: biotemperatura 1981–2024", cifra_mc: "probabilidade média de manter a zona",
    atlas_titulo: "Atlas", atlas_texto: "Mapas e gráficos continentais gerados com os dados do projeto. Clique em uma figura para ampliá-la.",
    figura: "Figura", cargando: "Carregando…", error_carga: "Erro ao carregar os dados", cerrar: "Fechar",
    rodape: "Dados: CHELSA V2.1 (1991–2020), TerraClimate, CRU TS, ERA5-Land · Limites: GADM 4.1 · Cálculos: agrometeorologiapy · Código e dados: GitHub",
    capa: "Camada", pais: "País", todos_paises: "Toda a América Latina", unidad: "Unidade de primeiro nível", todas_unidades: "Todas as unidades",
    opacidad: "Opacidade", leyenda: "Legenda",
    ayuda: "Escolha um país ou uma unidade, ou clique no mapa: verá a zona do ponto (1961–1990 e 1991–2020) e o resumo da unidade.",
    c_zona_1991_2020: "Zona de vida 1991–2020", c_zona_1961_1990: "Zona de vida 1961–1990", c_regiao: "Região latitudinal",
    c_faixa: "Faixa altitudinal", c_termica: "Classe térmica", c_umidade: "Província de umidade",
    c_mudanca: "Mudança 1961–90 → 1991–2020", c_tend_btt: "Tendência da biotemperatura (°C/década)",
    c_tend_p: "Tendência da precipitação (%/década)", c_mc: "Probabilidade de manter a zona (Monte Carlo)",
    c_velocidade: "Velocidade climática (km/década)",
    punto: "Ponto", zona_91: "Zona 1991–2020", zona_61: "Zona 1961–1990", fuera: "Fora da área classificada",
    sin_cambio: "sem mudança", cambio: "mudou",
    area: "Área", zona_mayor: "Zona majoritária", del_area: "da área",
    bt: "Biotemperatura", btt: "Biotemperatura térmica", p_anual: "Precipitação anual", etp: "ETP de Holdridge", razao: "Razão ETP/P",
    elev: "Elevação (média; mín.–máx.)", cambio_zona: "Mudou de zona", mas_calida: "mais quente", mas_seca: "mais seca", mas_humeda: "mais úmida",
    tend_bt: "Tendência biotemperatura", sig_area: "da área com tendência significativa", tend_p: "Tendência precipitação",
    sig_menos: "significativamente menos chuva", sig_mas: "significativamente mais chuva",
    mc: "Prob. de manter a zona", vel: "Velocidade climática (mediana)",
    composicion: "Composição (% da área)", climograma: "Climograma (CHELSA 1991–2020)", precip: "Precipitação (mm)", temp: "Temperatura (°C)",
    csv: "Baixar CSV", abrir_app: "Ver séries do ponto no Earth Engine",
    meses: ["Jan","Fev","Mar","Abr","Mai","Jun","Jul","Ago","Set","Out","Nov","Dez"],
    fuente: "Mapa a ~3 km (moda de 1 km) em Web Mercator; o mapa a 1 km e as séries do ponto estão no app do Earth Engine.",
  },
  en: {
    app_subtitulo: "Holdridge life zones · Latin America",
    m_inicio: "Home", m_mapa: "Interactive map", m_atlas: "Atlas", m_app: "Earth Engine app", m_codigo: "Code and data",
    hero_titulo: "Holdridge life zones of continental Latin America",
    hero_texto: "Full Holdridge classification (life zone, latitudinal region and altitudinal belt) at 1 km for the 1991–2020 normal (CHELSA V2.1) and the 1961–1990 normal, validated against stations, national maps and climate products, with the changes observed since the mid-twentieth century. Explore by country and by first-level unit (state, department, province, region).",
    card_zona: "Full life zone: 251 combinations of zone, region and belt; colours by humidity (hue) and thermal class (lightness).",
    card_ejes: "The axes one by one: latitudinal region, altitudinal belt, thermal class and humidity province.",
    card_cambio: "Which zones changed between 1961–1990 and 1991–2020, and in which direction: warmer, drier, wetter.",
    card_tend: "Trends 1981–2024 of biotemperature and precipitation, only where significant (FDR).",
    abrir_mapa: "Open map",
    cifras: "In numbers",
    cifra_area: "km² classified", cifra_cambio: "of the area changed zone (1961–90 → 1991–2020)",
    cifra_bt: "°C per decade: biotemperature 1981–2024", cifra_mc: "mean probability of keeping the zone",
    atlas_titulo: "Atlas", atlas_texto: "Continental maps and charts made from the project data. Click on a figure to enlarge it.",
    figura: "Figure", cargando: "Loading…", error_carga: "Error loading the data", cerrar: "Close",
    rodape: "Data: CHELSA V2.1 (1991–2020), TerraClimate, CRU TS, ERA5-Land · Boundaries: GADM 4.1 · Computation: agrometeorologiapy · Code and data: GitHub",
    capa: "Layer", pais: "Country", todos_paises: "All Latin America", unidad: "First-level unit", todas_unidades: "All units",
    opacidad: "Opacity", leyenda: "Legend",
    ayuda: "Choose a country or a unit, or click on the map: you will see the zone at the point (1961–1990 and 1991–2020) and the summary of the unit.",
    c_zona_1991_2020: "Life zone 1991–2020", c_zona_1961_1990: "Life zone 1961–1990", c_regiao: "Latitudinal region",
    c_faixa: "Altitudinal belt", c_termica: "Thermal class", c_umidade: "Humidity province",
    c_mudanca: "Change 1961–90 → 1991–2020", c_tend_btt: "Biotemperature trend (°C/decade)",
    c_tend_p: "Precipitation trend (%/decade)", c_mc: "Probability of keeping the zone (Monte Carlo)",
    c_velocidade: "Climate velocity (km/decade)",
    punto: "Point", zona_91: "Zone 1991–2020", zona_61: "Zone 1961–1990", fuera: "Outside the classified area",
    sin_cambio: "unchanged", cambio: "changed",
    area: "Area", zona_mayor: "Majority zone", del_area: "of the area",
    bt: "Biotemperature", btt: "Thermal biotemperature", p_anual: "Annual precipitation", etp: "Holdridge PET", razao: "PET/P ratio",
    elev: "Elevation (mean; min–max)", cambio_zona: "Changed zone", mas_calida: "warmer", mas_seca: "drier", mas_humeda: "wetter",
    tend_bt: "Biotemperature trend", sig_area: "of the area with a significant trend", tend_p: "Precipitation trend",
    sig_menos: "significantly less rain", sig_mas: "significantly more rain",
    mc: "Prob. of keeping the zone", vel: "Climate velocity (median)",
    composicion: "Composition (% of area)", climograma: "Climograph (CHELSA 1991–2020)", precip: "Precipitation (mm)", temp: "Temperature (°C)",
    csv: "Download CSV", abrir_app: "Point series in Earth Engine",
    meses: ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"],
    fuente: "Map at ~3 km (mode of 1 km) in Web Mercator; the 1 km map and the point series are in the Earth Engine app.",
  },
};
const LOCALE = { es: "es-ES", pt: "pt-BR", en: "en-US" };
let LANG = (new URLSearchParams(location.search).get("lang") || localStorage.getItem("lang") || "es");
if (!I18N[LANG]) LANG = "es";
const t = k => (I18N[LANG][k] !== undefined ? I18N[LANG][k] : k);

function aplicarIdioma() {
  document.documentElement.lang = LANG;
  document.querySelectorAll("[data-i18n]").forEach(e => { e.textContent = t(e.dataset.i18n); });
  document.querySelectorAll("[data-i18n-html]").forEach(e => { e.innerHTML = t(e.dataset.i18nHtml); });
  document.querySelectorAll(".lang-btn").forEach(b => {
    const on = b.dataset.lang === LANG;
    b.classList.toggle("bg-emerald-700", on); b.classList.toggle("text-white", on);
  });
}
function trocarIdioma(l) {
  LANG = l; localStorage.setItem("lang", l);
  const u = new URL(location.href); u.searchParams.set("lang", l); history.replaceState(null, "", u);
  aplicarIdioma();
  if (typeof aoTrocarIdioma === "function") aoTrocarIdioma();
}
