/**
 * Holdridge life zones of continental Latin America — Earth Engine app (ES · PT · EN).
 *
 * Layers (assets uploaded by gee/upload_assets.py to projects/fcoliveira/assets/holdridge_latam):
 *   life zones 1991–2020 and 1961–1990 (1 km, mode 3×3), the three axes (latitudinal region, altitudinal belt,
 *   humidity province) and the thermal class, change 1961–90 → 1991–2020 by kind, trends 1981–2024 (Sen per decade,
 *   only FDR-significant cells by default), climate velocity, Monte Carlo probability of the zone, ensemble entropy,
 *   the FAO Level I ecological zones (Audebert et al. 2024) and the IPCC default climate zones (IPCC 2019 Refinement,
 *   Vol. 4, Ch. 3, Fig. 3A.5.2) in both periods, and their change 1961–90 → 1991–2020 by kind (thermal or hydric).
 * Interaction: split panel (left × right, any layer and period on each side), country and first-level unit filter
 *   with the zone composition of both periods, click on a point for the zone, the axes, BT/P/PET ratio, the annual
 *   TerraClimate series with the Sen slope, the decadal path in the Holdridge space, and the zone of each moving
 *   30-year normal ending 1990–2024 (CHELSA 1991–2020 + TerraClimate anomaly, as p09f), with a CSV of the series.
 *
 * Code Editor: put holdridge.js, legend.js and app.js in the repository REPO (see gee/README.md) and run app.js.
 */
var ROOT = 'projects/fcoliveira/assets/holdridge_latam/';
var ZONE_BANDS = ['zona', 'zona_moda3x3', 'id38', 'regiao', 'faixa'];
var REPO = 'users/fcoliveira/holdridge_latam:';
var H = require(REPO + 'holdridge.js');
var LEG = require(REPO + 'legend.js').legend;

// ---------------------------------------------------------------------------------------------------------
// Data
// ---------------------------------------------------------------------------------------------------------
var Z = {
  // Uploaded by hand from the Release files (bands b1…b5); renamed here.
  '1991_2020': ee.Image(ROOT + 'holdridge_latam_1991_2020').rename(ZONE_BANDS),
  '1961_1990': ee.Image(ROOT + 'holdridge_latam_1961_1990').rename(ZONE_BANDS)
};
var VARS = ee.Image(ROOT + 'vars_1991_2020');
var TRENDS = ee.Image(ROOT + 'trends_1981_2024');
var VELOCITY = ee.Image(ROOT + 'velocity');
var MC = ee.Image(ROOT + 'mc_probability');
var ENSEMBLE = ee.Image(ROOT + 'ensemble_005deg');
var NORMALS = ee.Image(ROOT + 'chelsa_normals_1991_2020');
var PET_PM = ee.ImageCollection(ee.List.sequence(1, 12).map(function (m) {      // pet_m01…pet_m12, mm/month ×10
  return ee.Image(ee.String(ROOT + 'pet_m').cat(ee.Number(m).format('%02d')));
})).sum().multiply(0.1);   // mm/yr
var DEM = ee.Image(ROOT + 'dem');
var FROST91 = ee.Image(ROOT + 'frost_days_1991_2020').multiply(0.1);
var FROST61 = ee.Image(ROOT + 'frost_days_1961_1990').multiply(0.1);
var ADM1 = ee.FeatureCollection(ROOT + 'adm1_latam');
var TC = ee.ImageCollection('IDAHO_EPSCOR/TERRACLIMATE');
var FROST_THRESHOLD = 0.5;
var P_FLOOR = 10;
var MONTHS = ['01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12'];

var CODES = LEG.codes;
var INDEX = CODES.map(function (c, i) { return i; });
var THERMAL = LEG.thermal;                        // per code: 1..7
var HUMID = LEG.humidity.map(function (h) { return h < 0 ? 8 : h; });   // 8 = nival / none

// ---------------------------------------------------------------------------------------------------------
// Text (ES · PT · EN)
// ---------------------------------------------------------------------------------------------------------
var TXT = {
  es: {fao1: "Zonas FAO nivel I", fao1Change: "Cambio de la zona FAO nivel I", ipcc: "Zona climática IPCC", ipccChange: "Cambio de la zona climática IPCC",
       fao1Help: "Zona ecológica FAO nivel I (Audebert et al. 2024): agregación de los hexágonos de Holdridge.",
       ipccHelp: "Zona climática por defecto del IPCC (Refinamiento 2019, Vol. 4, Cap. 3), calculada aquí con CHELSA (ETP Penman-Monteith); el mapa oficial usa CRU TS 1985–2015. Cálculo en vivo.",
       thWarmer: "cambio térmico, más cálida", thColder: "cambio térmico, más fría", hyDrier: "cambio hídrico, más seca", hyWetter: "cambio hídrico, más húmeda",
       ipccNames: ["Tropical montano", "Tropical muy húmedo", "Tropical húmedo", "Tropical seco", "Templado cálido húmedo", "Templado cálido seco", "Templado frío húmedo", "Templado frío seco", "Boreal húmedo", "Boreal seco", "Polar húmedo", "Polar seco"],
       movingLayer: 'Normal móvil de 30 años (deslizar)', movingHelp: 'Zona de la normal 30 años que termina en el año elegido (TerraClimate sobre CHELSA; cálculo en vivo, lento).',
       title: 'Zonas de vida de Holdridge · América Latina', subtitle: 'CHELSA 1 km · 1961–1990 y 1991–2020',
       lang: 'Idioma', left: 'Izquierda', right: 'Derecha', layer: 'Capa', period: 'Período', country: 'País',
       unit: 'Unidad (1.er nivel)', all: '— todos —', click: 'Haga clic en el mapa para ver la zona y las series.',
       zone: 'Zona de vida', region: 'Región latitudinal', belt: 'Piso altitudinal', humidity: 'Provincia de humedad',
       thermal: 'Clase térmica', change: 'Cambio 1961–90 → 1991–2020', trendT: 'Tendencia de la biotemperatura (°C/década)',
       trendP: 'Tendencia de log₂ P (/década)', trendR: 'Tendencia de log₂ razón ETP (/década)',
       velocity: 'Velocidad climática (km/década)', mc: 'Probabilidad de la zona (Monte Carlo)',
       ensemble: 'Entropía del ensamble (bits)', composition: 'Composición (% del área)', loading: 'Calculando…',
       series: 'Serie anual TerraClimate', space: 'Trayectoria en el espacio de Holdridge (décadas)',
       moving: 'Zona de las normales móviles de 30 años', csv: 'Descargar CSV', sen: 'Sen',
       unchanged: 'sin cambio', warmer: 'más cálida', colder: 'más fría', drier: 'más seca', wetter: 'más húmeda',
       other: 'otro', sigOnly: 'solo celdas significativas (FDR)', bt: 'Biotemperatura', p: 'Precipitación anual',
       ratio: 'Razón ETP', windowEnd: 'último año de la ventana', about: 'Método, datos y código: github.com/fcoliveira-utfpr/holdridge_latam'},
  pt: {fao1: "Zonas FAO nível I", fao1Change: "Mudança da zona FAO nível I", ipcc: "Zona climática IPCC", ipccChange: "Mudança da zona climática IPCC",
       fao1Help: "Zona ecológica FAO nível I (Audebert et al. 2024): agregação dos hexágonos de Holdridge.",
       ipccHelp: "Zona climática padrão do IPCC (Refinamento 2019, Vol. 4, Cap. 3), calculada aqui com o CHELSA (ETP Penman-Monteith); o mapa oficial usa CRU TS 1985–2015. Cálculo ao vivo.",
       thWarmer: "mudança térmica, mais quente", thColder: "mudança térmica, mais fria", hyDrier: "mudança hídrica, mais seca", hyWetter: "mudança hídrica, mais úmida",
       ipccNames: ["Tropical montano", "Tropical muito úmido", "Tropical úmido", "Tropical seco", "Temperado quente úmido", "Temperado quente seco", "Temperado frio úmido", "Temperado frio seco", "Boreal úmido", "Boreal seco", "Polar úmido", "Polar seco"],
       movingLayer: 'Normal móvel de 30 anos (deslizar)', movingHelp: 'Zona da normal de 30 anos que termina no ano escolhido (TerraClimate sobre CHELSA; cálculo ao vivo, lento).',
       title: 'Zonas de vida de Holdridge · América Latina', subtitle: 'CHELSA 1 km · 1961–1990 e 1991–2020',
       lang: 'Idioma', left: 'Esquerda', right: 'Direita', layer: 'Camada', period: 'Período', country: 'País',
       unit: 'Unidade (1º nível)', all: '— todos —', click: 'Clique no mapa para ver a zona e as séries.',
       zone: 'Zona de vida', region: 'Região latitudinal', belt: 'Faixa altitudinal', humidity: 'Província de umidade',
       thermal: 'Classe térmica', change: 'Mudança 1961–90 → 1991–2020', trendT: 'Tendência da biotemperatura (°C/década)',
       trendP: 'Tendência de log₂ P (/década)', trendR: 'Tendência de log₂ razão ETP (/década)',
       velocity: 'Velocidade climática (km/década)', mc: 'Probabilidade da zona (Monte Carlo)',
       ensemble: 'Entropia do ensemble (bits)', composition: 'Composição (% da área)', loading: 'Calculando…',
       series: 'Série anual TerraClimate', space: 'Trajetória no espaço de Holdridge (décadas)',
       moving: 'Zona das normais móveis de 30 anos', csv: 'Baixar CSV', sen: 'Sen',
       unchanged: 'sem mudança', warmer: 'mais quente', colder: 'mais fria', drier: 'mais seca', wetter: 'mais úmida',
       other: 'outra', sigOnly: 'só células significativas (FDR)', bt: 'Biotemperatura', p: 'Precipitação anual',
       ratio: 'Razão ETP', windowEnd: 'último ano da janela', about: 'Método, dados e código: github.com/fcoliveira-utfpr/holdridge_latam'},
  en: {fao1: "FAO Level I zones", fao1Change: "Change of the FAO Level I zone", ipcc: "IPCC climate zone", ipccChange: "Change of the IPCC climate zone",
       fao1Help: "FAO Level I ecological zone (Audebert et al. 2024): aggregation of the Holdridge hexagons.",
       ipccHelp: "IPCC default climate zone (2019 Refinement, Vol. 4, Ch. 3), computed here with CHELSA (Penman-Monteith PET); the official map uses CRU TS 1985–2015. Computed live.",
       thWarmer: "thermal change, warmer", thColder: "thermal change, colder", hyDrier: "hydric change, drier", hyWetter: "hydric change, wetter",
       ipccNames: ["Tropical montane", "Tropical wet", "Tropical moist", "Tropical dry", "Warm temperate moist", "Warm temperate dry", "Cool temperate moist", "Cool temperate dry", "Boreal moist", "Boreal dry", "Polar moist", "Polar dry"],
       movingLayer: 'Moving 30-year normal (slider)', movingHelp: 'Zone of the 30-year normal ending in the chosen year (TerraClimate on CHELSA; computed live, slow).',
       title: 'Holdridge life zones · Latin America', subtitle: 'CHELSA 1 km · 1961–1990 and 1991–2020',
       lang: 'Language', left: 'Left', right: 'Right', layer: 'Layer', period: 'Period', country: 'Country',
       unit: 'Unit (first level)', all: '— all —', click: 'Click on the map for the zone and the series.',
       zone: 'Life zone', region: 'Latitudinal region', belt: 'Altitudinal belt', humidity: 'Humidity province',
       thermal: 'Thermal class', change: 'Change 1961–90 → 1991–2020', trendT: 'Trend of biotemperature (°C/decade)',
       trendP: 'Trend of log₂ P (/decade)', trendR: 'Trend of log₂ PET ratio (/decade)',
       velocity: 'Climate velocity (km/decade)', mc: 'Probability of the zone (Monte Carlo)',
       ensemble: 'Ensemble entropy (bits)', composition: 'Composition (% of area)', loading: 'Computing…',
       series: 'Annual TerraClimate series', space: 'Path in the Holdridge space (decades)',
       moving: 'Zone of the moving 30-year normals', csv: 'Download CSV', sen: 'Sen',
       unchanged: 'unchanged', warmer: 'warmer', colder: 'colder', drier: 'drier', wetter: 'wetter',
       other: 'other', sigOnly: 'significant cells only (FDR)', bt: 'Biotemperature', p: 'Annual precipitation',
       ratio: 'PET ratio', windowEnd: 'last year of the window', about: 'Method, data and code: github.com/fcoliveira-utfpr/holdridge_latam'}
};
var state = {lang: ui.url.get('lang', 'es'), sigOnly: true, point: null,
             movingEnd: 2024, left: {layer: 'zone', period: '1961_1990'}, right: {layer: 'zone', period: '1991_2020'}};
function t(k) { return TXT[state.lang][k]; }

// ---------------------------------------------------------------------------------------------------------
// Layers
// ---------------------------------------------------------------------------------------------------------
var CHANGE_COLORS = ['e9e9e9', 'd6452b', '2b6fd6', 'c08a2d', '2a9d8f', '6f6f6f'];
var REGION_COLORS = ['191919', '3b3b6b', '0e3d7e', '2370cd', '6aabf1', 'f2c14e', 'd6452b'];        // 1..7
var BELT_COLORS = ['e8e0c8', '191919', '5a3e8e', '0e3d7e', '2370cd', '6aabf1', 'cce3fd'];           // 0 basal, 1..6
var THERMAL_COLORS = ['191919', '5a3e8e', '0e3d7e', '2370cd', '6aabf1', 'f2c14e', 'd6452b'];      // 1..7
var DIVERG = ['0e3d7e', '257de0', '9dc8f7', 'efefef', 'f6b4b4', 'ec4647', 'a8282a'];

function zoneCode(period) { return Z[period].select('zona_moda3x3'); }
function thermalOf(code) { return code.remap(CODES, THERMAL); }
function humidityOf(code) { return code.remap(CODES, HUMID); }

function changeKind() {
  var z0 = zoneCode('1961_1990'), z1 = zoneCode('1991_2020');
  var t0 = thermalOf(z0), t1 = thermalOf(z1), h0 = humidityOf(z0), h1 = humidityOf(z1);
  var k = ee.Image(5);
  k = k.where(z0.eq(z1), 0);
  var ch = z0.neq(z1);
  k = k.where(ch.and(t1.gt(t0)), 1).where(ch.and(t1.lt(t0)), 2);
  var sameT = ch.and(t1.eq(t0)).and(h0.lt(8)).and(h1.lt(8));
  k = k.where(sameT.and(h1.lt(h0)), 3).where(sameT.and(h1.gt(h0)), 4);
  return k.updateMask(z0.gt(0).and(z1.gt(0)));
}

// FAO Level I (from the zone code) and IPCC climate zones (computed from the CHELSA normals)
var FAO1 = LEG.fao1;
var FAO1_ROW = LEG.fao1Row, FAO1_WET = LEG.fao1Wet;
function fao1Of(code) { return code.remap(CODES, FAO1); }

var IPCC_COLORS = ['8c6bb1', '0b6e4f', '45a66a', 'd9b35b', '6aabf1', 'f2c14e', '2370cd', 'c08a2d', '0e3d7e', 'a3825b',
                   'cce3fd', 'e8e0c8'];
var IPCC_GROUP = [0, 0, 0, 0, 1, 1, 2, 2, 3, 3, 4, 4];     // tropical, warm temperate, cool temperate, boreal, polar

function ipccClassify(T, P, pet, fd) {
  // IPCC 2019 Refinement, Vol. 4, Ch. 3, Fig. 3A.5.2 (as p05d_ipcc_zones.py): index 0..11 of TXT.ipccNames
  var mat = T.reduce(ee.Reducer.mean()), map = P.reduce(ee.Reducer.sum());
  var moist = map.divide(pet.max(1)).gt(1);
  var z = ee.Image(11).where(moist, 10);                                                        // polar
  var anyWarm = T.gte(10).reduce(ee.Reducer.max());
  z = z.where(anyWarm, ee.Image(9).where(moist, 8));                                            // boreal
  z = z.where(mat.gt(0), ee.Image(7).where(moist, 6));                                          // cool temperate
  z = z.where(mat.gt(10), ee.Image(5).where(moist, 4));                                         // warm temperate
  var trop = ee.Image(3).where(map.gt(1000), 2).where(map.gt(2000), 1).where(DEM.gt(1000), 0);
  return z.where(mat.gt(18).and(fd.lte(7)), trop).rename('ipcc');
}

var IPCC = {};
function ipccImage(period) {
  // 1991–2020: CHELSA normal and Penman-Monteith PET. 1961–1990: CHELSA shifted by the TerraClimate anomaly of
  // 1961–1990 against 1991–2020 (T additive, P by ratio, as the moving normal), PET scaled by the Holdridge PET
  // ratio of the two periods, frost days from the 1961–1990 frost map (p05d uses the 0.1° delta of the zone map).
  if (IPCC[period]) return IPCC[period];
  var base = chelsa(), lat = ee.Image.pixelLonLat().select('latitude');
  var bt1 = H.holdridge(base.T, base.P, DEM, FROST91.gte(FROST_THRESHOLD), lat).select('biotemperatura');
  var pet1 = PET_PM.where(PET_PM.lte(0), bt1.multiply(H.PET_FACTOR)).unmask(bt1.multiply(H.PET_FACTOR));
  var img;
  if (period === '1991_2020') {
    img = ipccClassify(base.T, base.P, pet1, FROST91);
  } else {
    var cw = tcClim(1961, 1990);
    var dT = cw.select(TSEL).subtract(C9120.select(TSEL));
    var rP = cw.select(PSEL).add(P_FLOOR).divide(C9120.select(PSEL).add(P_FLOOR)).clamp(0.25, 4);
    var T0 = base.T.add(dT), P0 = base.P.multiply(rP);
    var bt0 = H.holdridge(T0, P0, DEM, FROST61.gte(FROST_THRESHOLD), lat).select('biotemperatura');
    var pet0 = pet1.multiply(bt0.divide(bt1.max(1e-6))).where(bt1.lte(0), pet1);
    img = ipccClassify(T0, P0, pet0, FROST61);
  }
  IPCC[period] = img.updateMask(zoneCode('1991_2020').gt(0));
  return IPCC[period];
}

function kindChange(a, b, rowA, rowB, wetA, wetB) {
  // 0 unchanged, 1 thermal warmer, 2 thermal colder, 3 hydric drier, 4 hydric wetter
  var k = ee.Image(0);
  var th = a.neq(b).and(rowA.neq(rowB));
  var hy = a.neq(b).and(rowA.eq(rowB));
  return k.where(th.and(rowB.gt(rowA)), 1).where(th.and(rowB.lt(rowA)), 2)
          .where(hy.and(wetB.lt(wetA)), 3).where(hy.and(wetB.gte(wetA)), 4);
}

function fao1Change() {
  var a = fao1Of(zoneCode('1961_1990')), b = fao1Of(zoneCode('1991_2020'));
  var ix = FAO1_ROW.map(function (r, i) { return i; });
  return kindChange(a, b, a.remap(ix, FAO1_ROW), b.remap(ix, FAO1_ROW), a.remap(ix, FAO1_WET), b.remap(ix, FAO1_WET))
    .updateMask(zoneCode('1961_1990').gt(0).and(zoneCode('1991_2020').gt(0)));
}

function ipccChange() {
  var a = ipccImage('1961_1990'), b = ipccImage('1991_2020');
  var ix = IPCC_GROUP.map(function (g, i) { return i; });
  var row = IPCC_GROUP.map(function (g) { return 5 - g; });                // higher = warmer
  var wet = [4, 3, 2, 1, 2, 1, 2, 1, 2, 1, 2, 1];                          // montane counted as wet tropical
  return kindChange(a, b, a.remap(ix, row), b.remap(ix, row), a.remap(ix, wet), b.remap(ix, wet));
}
var KIND_COLORS = ['e9e9e9', 'd6452b', '2b6fd6', 'c08a2d', '2a9d8f'];

function trendLayer(band, lim) {
  var s = TRENDS.select(band + '_sen_decade');
  if (state.sigOnly) s = s.updateMask(TRENDS.select(band + '_fdr').eq(1));
  return {img: s, vis: {min: -lim, max: lim, palette: band === 'log2p' ? DIVERG : DIVERG.slice().reverse()}};
}

function layerFor(key, period) {
  var z = zoneCode(period);
  switch (key) {
    case 'zone': return {img: z.remap(CODES, INDEX).updateMask(z.gt(0)),
                         vis: {min: 0, max: CODES.length - 1, palette: LEG.colors}};
    case 'region': return {img: Z[period].select('regiao').selfMask(), vis: {min: 1, max: 7, palette: REGION_COLORS}};
    case 'belt': return {img: Z[period].select('faixa').updateMask(z.gt(0)), vis: {min: 0, max: 6, palette: BELT_COLORS}};
    case 'thermal': return {img: thermalOf(z).updateMask(z.gt(0)), vis: {min: 1, max: 7, palette: THERMAL_COLORS}};
    case 'humidity': return {img: humidityOf(z).updateMask(z.gt(0).and(humidityOf(z).lt(8))),
                             vis: {min: 0, max: 7, palette: LEG.provinceColors}};
    case 'movingLayer': var zm = movingImage(state.movingEnd);
      return {img: zm.remap(CODES, INDEX), vis: {min: 0, max: CODES.length - 1, palette: LEG.colors}};
    case 'change': return {img: changeKind(), vis: {min: 0, max: 5, palette: CHANGE_COLORS}};
    case 'fao1': return {img: fao1Of(z).updateMask(z.gt(0)), vis: {min: 0, max: LEG.fao1Colors.length - 1,
                                                                  palette: LEG.fao1Colors}};
    case 'fao1Change': return {img: fao1Change(), vis: {min: 0, max: 4, palette: KIND_COLORS}};
    case 'ipcc': return {img: ipccImage(period), vis: {min: 0, max: 11, palette: IPCC_COLORS}};
    case 'ipccChange': return {img: ipccChange(), vis: {min: 0, max: 4, palette: KIND_COLORS}};
    case 'trendT': return trendLayer('btt', 0.5);
    case 'trendP': return trendLayer('log2p', 0.15);
    case 'trendR': return trendLayer('log2ratio', 0.15);
    case 'velocity': return {img: VELOCITY.select('velocity_km_decade').abs().max(0.1).log10(),
                             vis: {min: -1, max: 2, palette: ['fdf0e8', 'f9c4a5', 'f47230', 'b8461a', '6e2810']}};
    case 'mc': return {img: MC.select('p_same_zone'), vis: {min: 0, max: 1, palette: ['eef5fd', '9dc8f7', '338ced', '0e3d7e']}};
    case 'ensemble': return {img: ENSEMBLE.select('entropy_bits'), vis: {min: 0, max: 2, palette: ['fdf0e8', 'f47230', '6e2810']}};
  }
}
var LAYER_KEYS = ['zone', 'movingLayer', 'region', 'belt', 'thermal', 'humidity', 'change', 'fao1', 'fao1Change', 'ipcc',
                  'ipccChange', 'trendT', 'trendP', 'trendR', 'velocity', 'mc', 'ensemble'];
var PERIOD_LAYERS = ['zone', 'region', 'belt', 'thermal', 'humidity', 'fao1', 'ipcc'];

// ---------------------------------------------------------------------------------------------------------
// Maps
// ---------------------------------------------------------------------------------------------------------
var leftMap = ui.Map(), rightMap = ui.Map();
[leftMap, rightMap].forEach(function (m) {
  m.setOptions('HYBRID');
  m.setControlVisibility({layerList: false, mapTypeControl: false, fullscreenControl: false});
  m.style().set('cursor', 'crosshair');
});
var linker = ui.Map.Linker([leftMap, rightMap]);
var split = ui.SplitPanel({firstPanel: leftMap, secondPanel: rightMap, wipe: true, style: {stretch: 'both'}});
leftMap.setCenter(-65, -15, 4);

function draw(side) {
  var m = side === 'left' ? leftMap : rightMap;
  var s = state[side];
  var L = layerFor(s.layer, s.period);
  m.layers().reset([ui.Map.Layer(L.img, L.vis, s.layer, true, 0.85)]);
  if (state.unitGeom) m.layers().add(ui.Map.Layer(ee.FeatureCollection([ee.Feature(state.unitGeom)])
    .style({color: '000000', fillColor: '00000000', width: 2}), {}, 'unit'));
  if (state.point) m.layers().add(ui.Map.Layer(state.point, {color: 'ff0000'}, 'point'));
}

// ---------------------------------------------------------------------------------------------------------
// Side panel
// ---------------------------------------------------------------------------------------------------------
var panel = ui.Panel({style: {width: '420px', padding: '8px'}});
var info = ui.Panel();
var legendPanel = ui.Panel();
var unitPanel = ui.Panel();

function label(text, style) { return ui.Label(text, style || {}); }
function swatch(color) {
  return ui.Label('', {backgroundColor: '#' + color, padding: '7px', margin: '1px', border: '1px solid #ccc'});
}

function legendFor(key) {
  var p = ui.Panel();
  p.add(label(t(key === 'zone' ? 'zone' : key), {fontWeight: 'bold', fontSize: '12px'}));
  if (key === 'movingLayer') {
    p.add(label(t('movingHelp'), {fontSize: '11px', color: '#666'}));
    p.add(ui.Slider({min: 1987, max: 2024, step: 1, value: state.movingEnd, style: {stretch: 'horizontal'},
      onChange: function (v) { state.movingEnd = v; ['left', 'right'].forEach(function (sd) {
        if (state[sd].layer === 'movingLayer') draw(sd); }); }}));
    key = 'zone';
  }
  var row = function (c, txt) {
    return ui.Panel([swatch(c), label(txt, {fontSize: '11px', margin: '2px 4px'})], ui.Panel.Layout.flow('horizontal'));
  };
  if (key === 'zone') {
    // thermal (rows) × humidity (columns) matrix of the 2-D palette
    var grid = ui.Panel({layout: ui.Panel.Layout.flow('vertical')});
    for (var th = 7; th >= 1; th--) {
      var r = ui.Panel({layout: ui.Panel.Layout.flow('horizontal')});
      for (var h = 0; h < 8; h++) {
        var c = 'ffffff';
        for (var i = 0; i < CODES.length; i++) {
          if (THERMAL[i] === th && LEG.humidity[i] === h && CODES[i] % 10 === 0) { c = LEG.colors[i]; break; }
        }
        r.add(swatch(c));
      }
      r.add(label(LEG.thermalNames[state.lang][th], {fontSize: '10px', margin: '2px 4px'}));
      grid.add(r);
    }
    grid.add(label(LEG.provinces[state.lang][0] + ' → ' + LEG.provinces[state.lang][7], {fontSize: '10px'}));
    p.add(grid);
  } else if (key === 'region') {
    for (var k = 7; k >= 1; k--) p.add(row(REGION_COLORS[k - 1], LEG.region[state.lang][k]));
  } else if (key === 'belt') {
    [0, 6, 5, 4, 3, 2, 1].forEach(function (b) { p.add(row(BELT_COLORS[b], LEG.belt[state.lang][b])); });
  } else if (key === 'thermal') {
    for (var k2 = 7; k2 >= 1; k2--) p.add(row(THERMAL_COLORS[k2 - 1], LEG.thermalNames[state.lang][k2]));
  } else if (key === 'humidity') {
    LEG.provinces[state.lang].forEach(function (n, i) { p.add(row(LEG.provinceColors[i], n)); });
  } else if (key === 'fao1') {
    p.add(label(t('fao1Help'), {fontSize: '11px', color: '#666'}));
    LEG.fao1Names[state.lang].forEach(function (n, i) { p.add(row(LEG.fao1Colors[i], n)); });
  } else if (key === 'ipcc') {
    p.add(label(t('ipccHelp'), {fontSize: '11px', color: '#666'}));
    t('ipccNames').forEach(function (n, i) { p.add(row(IPCC_COLORS[i], n)); });
  } else if (key === 'fao1Change' || key === 'ipccChange') {
    if (key === 'ipccChange') p.add(label(t('ipccHelp'), {fontSize: '11px', color: '#666'}));
    ['unchanged', 'thWarmer', 'thColder', 'hyDrier', 'hyWetter'].forEach(function (n, i) {
      p.add(row(KIND_COLORS[i], t(n)));
    });
  } else if (key === 'change') {
    ['unchanged', 'warmer', 'colder', 'drier', 'wetter', 'other'].forEach(function (n, i) {
      p.add(row(CHANGE_COLORS[i], t(n)));
    });
  } else {
    var L = layerFor(key, '1991_2020');
    var bar = ui.Thumbnail({image: ee.Image.pixelLonLat().select(0), params: {bbox: [0, 0, 1, 0.1], dimensions: '200x12',
      min: 0, max: 1, palette: L.vis.palette}, style: {stretch: 'horizontal', margin: '2px 8px'}});
    var lo = key === 'velocity' ? '0.1' : String(L.vis.min), hi = key === 'velocity' ? '100' : String(L.vis.max);
    p.add(bar);
    p.add(ui.Panel([label(lo, {fontSize: '10px'}), label(hi, {fontSize: '10px', textAlign: 'right', stretch: 'horizontal'})],
                   ui.Panel.Layout.flow('horizontal')));
    if (key.indexOf('trend') === 0) p.add(ui.Checkbox(t('sigOnly'), state.sigOnly, function (v) {
      state.sigOnly = v; draw('left'); draw('right');
    }));
  }
  return p;
}

function sideControls(side) {
  var s = state[side];
  var layers = ui.Select({items: LAYER_KEYS.map(function (k) { return {label: t(k), value: k}; }), value: s.layer,
    onChange: function (v) { s.layer = v; draw(side); renderLegend(); }});
  var period = ui.Select({items: [{label: '1961–1990', value: '1961_1990'}, {label: '1991–2020', value: '1991_2020'}],
    value: s.period, onChange: function (v) { s.period = v; draw(side); }});
  return ui.Panel([label(t(side), {fontWeight: 'bold', width: '70px'}), layers, period], ui.Panel.Layout.flow('horizontal'));
}

function renderLegend() {
  legendPanel.clear();
  legendPanel.add(legendFor(state.left.layer));
  if (state.right.layer !== state.left.layer) legendPanel.add(legendFor(state.right.layer));
}

// country / unit filter with the composition of both periods
var countrySelect, unitSelect;
function composition(geom) {
  unitPanel.clear();
  unitPanel.add(label(t('loading')));
  var area = ee.Image.pixelArea().divide(1e6);
  var grp = function (period) {
    return area.addBands(zoneCode(period)).reduceRegion({reducer: ee.Reducer.sum().group(1, 'zona'), geometry: geom,
      scale: 1000, maxPixels: 1e10, bestEffort: true}).get('groups');
  };
  ee.Dictionary({a: grp('1961_1990'), b: grp('1991_2020')}).evaluate(function (r) {
    unitPanel.clear();
    if (!r) return;
    var tot = function (g) { return g.reduce(function (s, x) { return s + x.sum; }, 0); };
    var ta = tot(r.a), tb = tot(r.b), byCode = {};
    r.a.forEach(function (x) { byCode[x.zona] = byCode[x.zona] || [0, 0]; byCode[x.zona][0] = 100 * x.sum / ta; });
    r.b.forEach(function (x) { byCode[x.zona] = byCode[x.zona] || [0, 0]; byCode[x.zona][1] = 100 * x.sum / tb; });
    var rows = Object.keys(byCode).filter(function (c) { return +c > 0; }).sort(function (x, y) {
      return byCode[y][1] - byCode[x][1]; }).slice(0, 12);
    var dt = [['zone', '1961–1990', '1991–2020']].concat(rows.map(function (c) {
      var i = CODES.indexOf(+c);
      return [i >= 0 ? LEG.names[state.lang][i] : c, byCode[c][0], byCode[c][1]];
    }));
    unitPanel.add(ui.Chart(dt, 'BarChart', {title: t('composition'), legend: {position: 'top'}, height: 360,
      chartArea: {left: 170, width: '55%'}, colors: ['#9dc8f7', '#1b64be'], hAxis: {title: '%'}}));
  });
}

function buildFilter() {
  countrySelect = ui.Select({placeholder: t('country'), onChange: function (iso) {
    var f = ADM1.filter(ee.Filter.eq('GID_0', iso));
    state.unitGeom = f.geometry();
    leftMap.centerObject(f, 5);
    composition(state.unitGeom);
    draw('left'); draw('right');
    f.aggregate_array('NAME_1').distinct().sort().evaluate(function (names) {
      unitSelect.items().reset([t('all')].concat(names));
      unitSelect.setValue(null, false);
    });
  }});
  unitSelect = ui.Select({placeholder: t('unit'), onChange: function (n) {
    if (!n || n === t('all')) return;
    var f = ADM1.filter(ee.Filter.and(ee.Filter.eq('GID_0', countrySelect.getValue()), ee.Filter.eq('NAME_1', n)));
    state.unitGeom = f.geometry();
    leftMap.centerObject(f, 7);
    composition(state.unitGeom);
    draw('left'); draw('right');
  }});
  ADM1.distinct('GID_0').sort('COUNTRY').evaluate(function (fc) {
    countrySelect.items().reset(fc.features.map(function (f) {
      return {label: f.properties.COUNTRY, value: f.properties.GID_0};
    }));
  });
  return ui.Panel([countrySelect, unitSelect], ui.Panel.Layout.flow('horizontal'));
}

function render() {
  panel.clear();
  panel.add(label(t('title'), {fontSize: '18px', fontWeight: 'bold', margin: '4px 8px 0 8px'}));
  panel.add(label(t('subtitle'), {fontSize: '12px', color: '#666', margin: '0 8px 8px 8px'}));
  panel.add(ui.Select({items: [{label: 'Español', value: 'es'}, {label: 'Português', value: 'pt'},
                               {label: 'English', value: 'en'}], value: state.lang,
    onChange: function (v) { state.lang = v; ui.url.set('lang', v); render(); }}));
  panel.add(sideControls('left'));
  panel.add(sideControls('right'));
  panel.add(legendPanel);
  renderLegend();
  panel.add(buildFilter());
  panel.add(unitPanel);
  panel.add(info);
  if (!state.point) { info.clear(); info.add(label(t('click'), {color: '#666'})); }
  panel.add(label(t('about'), {fontSize: '11px', color: '#666'}));
}

// ---------------------------------------------------------------------------------------------------------
// Point: values, series, Holdridge space, moving normals
// ---------------------------------------------------------------------------------------------------------
function tcYear(y) {
  var c = TC.filterDate(ee.Date.fromYMD(y, 1, 1), ee.Date.fromYMD(ee.Number(y).add(1), 1, 1));
  var tm = c.map(function (i) { return i.select('tmmx').add(i.select('tmmn')).multiply(0.05); });
  return ee.Image.cat([tm.map(function (i) { return i.clamp(0, 30); }).mean().rename('btt'),
                       c.select('pr').sum().rename('p')]);
}

function tcClim(y0, y1) {
  // 24-band image: T_01..T_12 (°C) and P_01..P_12 (mm/month), TerraClimate means over y0–y1 (ee.Number or int)
  var c = TC.filterDate(ee.Date.fromYMD(y0, 1, 1), ee.Date.fromYMD(ee.Number(y1).add(1), 1, 1));
  var bands = [];
  MONTHS.forEach(function (m, k) {
    var cm = c.filter(ee.Filter.calendarRange(k + 1, k + 1, 'month'));
    bands.push(cm.map(function (i) { return i.select('tmmx').add(i.select('tmmn')).multiply(0.05); }).mean().rename('T_' + m));
  });
  MONTHS.forEach(function (m, k) {
    bands.push(c.filter(ee.Filter.calendarRange(k + 1, k + 1, 'month')).select('pr').mean().rename('P_' + m));
  });
  return ee.Image.cat(bands);
}

function chelsa() {
  var T = NORMALS.select(MONTHS.map(function (m) { return 'tas_' + m; })).multiply(0.01);
  var P = NORMALS.select(MONTHS.map(function (m) { return 'pr_' + m; })).multiply(0.1);
  return {T: T, P: P};
}

var TSEL = MONTHS.map(function (m) { return 'T_' + m; }), PSEL = MONTHS.map(function (m) { return 'P_' + m; });
var C9120 = tcClim(1991, 2020);
var DTREF = tcClim(1961, 1990).select(TSEL).subtract(C9120.select(TSEL)).reduce(ee.Reducer.mean());

function movingImage(end) {
  // zone of the 30-year normal ending in `end` (delta method on CHELSA 1991–2020, as p09f); frost days
  // interpolated linearly in the mean ΔT between the 1991–2020 and the 1961–1990 frost maps
  end = ee.Number(end);
  var base = chelsa();
  var cw = tcClim(end.subtract(29), end);
  var dT = cw.select(TSEL).subtract(C9120.select(TSEL));
  var rP = cw.select(PSEL).add(P_FLOOR).divide(C9120.select(PSEL).add(P_FLOOR)).clamp(0.25, 4);
  var w = dT.reduce(ee.Reducer.mean()).divide(DTREF).updateMask(DTREF.abs().gte(0.02)).unmask(0);
  var fd = FROST91.add(FROST61.subtract(FROST91).multiply(w)).max(0);
  var lat = ee.Image.pixelLonLat().select('latitude');
  return H.holdridge(base.T.add(dT), base.P.multiply(rP), DEM, fd.gte(FROST_THRESHOLD), lat).select('zona')
    .updateMask(zoneCode('1991_2020').gt(0));
}

function movingZones(pt) {
  return ee.FeatureCollection(ee.List.sequence(1990, 2024).map(function (e) {
    var v = movingImage(e).reduceRegion({reducer: ee.Reducer.first(), geometry: pt, scale: 1000});
    return ee.Feature(null, {end: e, zona: v.get('zona')});
  }));
}

function nameOf(code) {
  var i = CODES.indexOf(code);
  return i >= 0 ? LEG.names[state.lang][i] : String(code);
}

function showPoint(coords) {
  var pt = ee.Geometry.Point([coords.lon, coords.lat]);
  state.point = pt;
  draw('left'); draw('right');
  info.clear();
  info.add(label(coords.lat.toFixed(3) + ', ' + coords.lon.toFixed(3), {fontWeight: 'bold'}));
  info.add(label(t('loading')));
  var img = ee.Image.cat([Z['1961_1990'].select('zona').rename('z61'), Z['1991_2020'].select('zona').rename('z91'),
    Z['1991_2020'].select(['regiao', 'faixa']), VARS.select(['biotemperatura_termica', 'P_anual', 'razao_ETP']),
    TRENDS.select(['btt_sen_decade', 'btt_fdr', 'log2p_sen_decade', 'log2p_fdr']), MC.select('p_same_zone'),
    VELOCITY.select('velocity_km_decade'), DEM]);
  img.reduceRegion({reducer: ee.Reducer.first(), geometry: pt, scale: 1000}).evaluate(function (v) {
    info.clear();
    info.add(label(coords.lat.toFixed(3) + ', ' + coords.lon.toFixed(3) + (v && v.elev_m !== null ?
      ' · ' + Math.round(v.elev_m) + ' m' : ''), {fontWeight: 'bold'}));
    if (!v || !v.z91) { info.add(label('—')); return; }
    var i91 = CODES.indexOf(v.z91);
    var row = function (k, val) { return label(k + ': ' + val, {fontSize: '12px', margin: '1px 8px'}); };
    info.add(row(t('zone') + ' 1991–2020', nameOf(v.z91)));
    info.add(row(t('zone') + ' 1961–1990', nameOf(v.z61) + (v.z61 === v.z91 ? '' : '  ⟶ ' + t('change'))));
    info.add(row(t('region'), LEG.region[state.lang][v.regiao]));
    info.add(row(t('belt'), LEG.belt[state.lang][v.faixa]));
    if (i91 >= 0 && LEG.humidity[i91] >= 0) info.add(row(t('humidity'), LEG.provinces[state.lang][LEG.humidity[i91]]));
    info.add(row(t('bt'), v.biotemperatura_termica.toFixed(1) + ' °C · ' + t('p') + ' ' + Math.round(v.P_anual) +
                 ' mm · ' + t('ratio') + ' ' + v.razao_ETP.toFixed(2)));
    var f61 = CODES.indexOf(v.z61);
    if (i91 >= 0) info.add(row(t('fao1'), LEG.fao1Names[state.lang][FAO1[i91]] +
      (f61 >= 0 && FAO1[f61] !== FAO1[i91] ? '  (1961–1990: ' + LEG.fao1Names[state.lang][FAO1[f61]] + ')' : '')));
    var ipccRow = label(t('ipcc') + ': ' + t('loading'), {fontSize: '12px', margin: '1px 8px'});
    info.add(ipccRow);
    ee.Image.cat([ipccImage('1961_1990').rename('a'), ipccImage('1991_2020').rename('b')])
      .reduceRegion({reducer: ee.Reducer.first(), geometry: pt, scale: 1000}).evaluate(function (q) {
        var n = t('ipccNames');
        if (!q || q.b === null || q.b === undefined) { ipccRow.setValue(t('ipcc') + ': —'); return; }
        ipccRow.setValue(t('ipcc') + ': ' + n[q.b] + (q.a !== null && q.a !== q.b ? '  (1961–1990: ' + n[q.a] + ')' : ''));
      });
    if (v.btt_sen_decade !== null) info.add(row(t('trendT'), v.btt_sen_decade.toFixed(2) + (v.btt_fdr ? ' *' : '')));
    if (v.p_same_zone !== null) info.add(row(t('mc'), v.p_same_zone.toFixed(2)));
    if (v.velocity_km_decade !== null) info.add(row(t('velocity'), v.velocity_km_decade.toFixed(1)));
    pointCharts(pt);
  });
}

function pointCharts(pt) {
  // annual series 1958–2024 with the Sen slope
  var years = ee.List.sequence(1958, 2024);
  var series = ee.FeatureCollection(years.map(function (y) {
    var v = tcYear(y).reduceRegion({reducer: ee.Reducer.first(), geometry: pt, scale: 4638});
    return ee.Feature(null, v).set('year', y);
  }));
  var sen = series.reduceColumns(ee.Reducer.sensSlope(), ['year', 'btt']);
  var senP = series.map(function (f) { return f.set('log2p', ee.Number(f.get('p')).max(1).log().divide(Math.LN2)); })
    .reduceColumns(ee.Reducer.sensSlope(), ['year', 'log2p']);
  ee.Dictionary({bt: sen.get('slope'), p: senP.get('slope')}).evaluate(function (s) {
    var title = t('series') + ' · ' + t('sen') + ': ' + (s ? (10 * s.bt).toFixed(2) + ' °C/dec, ' +
      (10 * s.p).toFixed(3) + ' log₂P/dec' : '');
    info.add(ui.Chart.feature.byFeature(series, 'year', ['btt', 'p']).setChartType('LineChart').setOptions({
      title: title, height: 220, series: {0: {targetAxisIndex: 0, color: '#d6452b'}, 1: {targetAxisIndex: 1, color: '#257de0'}},
      vAxes: {0: {title: t('bt') + ' (°C)'}, 1: {title: 'P (mm)'}}, hAxis: {format: '####'}, legend: {position: 'none'},
      trendlines: {0: {color: '#a8282a', lineWidth: 1}, 1: {color: '#0e3d7e', lineWidth: 1}}}));
  });
  series.getDownloadURL('CSV', ['year', 'btt', 'p'], 'holdridge_point_series', function (url) {
    if (url) info.add(ui.Label(t('csv'), {fontSize: '12px'}, url));
  });
  // decadal path in the Holdridge space (log P × log PET ratio, both axes log)
  var decades = ee.List([1961, 1971, 1981, 1991, 2001, 2011]);
  var path = ee.FeatureCollection(decades.map(function (d) {
    d = ee.Number(d);
    var yrs = ee.List.sequence(d, d.add(9));
    var col = ee.ImageCollection(yrs.map(function (y) { return tcYear(y); }));
    var m = col.mean();
    var lat = ee.Image.pixelLonLat().select('latitude').abs();
    var v = m.reduceRegion({reducer: ee.Reducer.first(), geometry: pt, scale: 4638});
    // PET ratio with the Holdridge PET from the thermal biotemperature (approximation for the plot)
    return ee.Feature(null, {decade: d, p: v.get('p'), ratio: ee.Number(v.get('btt')).multiply(H.PET_FACTOR)
      .divide(ee.Number(v.get('p')).max(1))});
  }));
  info.add(ui.Chart.feature.byFeature(path, 'p', ['ratio']).setChartType('LineChart').setOptions({
    title: t('space'), height: 220, pointSize: 5, legend: {position: 'none'}, colors: ['#191919'],
    hAxis: {title: t('p') + ' (mm, log)', logScale: true}, vAxis: {title: t('ratio') + ' (log)', logScale: true}}));
  // moving 30-year normals ending 1990–2024
  var mz = movingZones(pt);
  mz.evaluate(function (fc) {
    if (!fc) return;
    var dt = [[t('windowEnd'), t('thermal'), t('humidity')]];
    var changes = [], prev = null;
    fc.features.forEach(function (f) {
      var c = f.properties.zona, i = CODES.indexOf(c);
      dt.push([f.properties.end, i >= 0 ? THERMAL[i] : null, i >= 0 && LEG.humidity[i] >= 0 ? LEG.humidity[i] + 1 : null]);
      if (prev !== null && c !== prev) changes.push(f.properties.end + ': ' + nameOf(c));
      prev = c;
    });
    info.add(ui.Chart(dt, 'LineChart', {title: t('moving'), height: 200, lineWidth: 2,
      series: {0: {color: '#d6452b'}, 1: {color: '#2a9d8f'}}, hAxis: {format: '####'},
      vAxis: {title: 'T class · humidity (1 = superarid … 8 = superhumid)'}}));
    info.add(label((fc.features.length ? nameOf(fc.features[0].properties.zona) + ' (1961–1990 + …)' : '') +
                   (changes.length ? ' → ' + changes.join(' → ') : ''), {fontSize: '11px'}));
  });
}

[leftMap, rightMap].forEach(function (m) { m.onClick(showPoint); });

// ---------------------------------------------------------------------------------------------------------
ui.root.clear();
ui.root.add(panel);
ui.root.add(split);
render();
draw('left');
draw('right');
// a point passed in the URL (from the site: #lat=…&lon=…)
var urlLat = parseFloat(ui.url.get('lat', 'NaN')), urlLon = parseFloat(ui.url.get('lon', 'NaN'));
if (!isNaN(urlLat) && !isNaN(urlLon)) {
  leftMap.setCenter(urlLon, urlLat, 8);
  showPoint({lat: urlLat, lon: urlLon});
}
