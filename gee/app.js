/**
 * Holdridge life zones of continental Latin America — Earth Engine app (ES · PT · EN).
 *
 * Layers (assets uploaded by gee/upload_assets.py to projects/fcoliveira/assets/holdridge_latam):
 *   life zones 1991–2020 and 1961–1990 (1 km, mode 3×3), the three axes (latitudinal region, altitudinal belt,
 *   humidity province) and the thermal class, change 1961–90 → 1991–2020 by kind, trends 1981–2024 (Sen per decade,
 *   only FDR-significant cells by default), climate velocity, Monte Carlo probability of the zone, ensemble entropy.
 * Interaction: split panel (left × right, any layer and period on each side), country and first-level unit filter
 *   with the zone composition of both periods, click on a point for the zone, the axes, BT/P/PET ratio, the annual
 *   TerraClimate series with the Sen slope, the decadal path in the Holdridge space, and the zone of each moving
 *   30-year normal ending 1990–2024 (CHELSA 1991–2020 + TerraClimate anomaly, as p09f), with a CSV of the series.
 *
 * Code Editor: put holdridge.js, legend.js and app.js in the repository REPO (see gee/README.md) and run app.js.
 */
var ROOT = 'projects/fcoliveira/assets/holdridge_latam/';
var REPO = 'users/fcoliveira/holdridge_latam:';
var H = require(REPO + 'holdridge.js');
var LEG = require(REPO + 'legend.js').legend;

// ---------------------------------------------------------------------------------------------------------
// Data
// ---------------------------------------------------------------------------------------------------------
var Z = {
  '1991_2020': ee.Image(ROOT + 'zones_1991_2020'),
  '1961_1990': ee.Image(ROOT + 'zones_1961_1990')
};
var VARS = ee.Image(ROOT + 'vars_1991_2020');
var TRENDS = ee.Image(ROOT + 'trends_1981_2024');
var VELOCITY = ee.Image(ROOT + 'velocity');
var MC = ee.Image(ROOT + 'mc_probability');
var ENSEMBLE = ee.Image(ROOT + 'ensemble_005deg');
var NORMALS = ee.Image(ROOT + 'chelsa_normals_1991_2020');
var DEM = ee.Image(ROOT + 'dem');
var FROST91 = ee.Image(ROOT + 'frost_days_1991_2020').multiply(0.1);
var FROST61 = ee.Image(ROOT + 'frost_days_1961_1990').multiply(0.1);
var ADM1 = ee.FeatureCollection(ROOT + 'adm1');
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
  es: {movingLayer: 'Normal móvil de 30 años (deslizar)', movingHelp: 'Zona de la normal 30 años que termina en el año elegido (TerraClimate sobre CHELSA; cálculo en vivo, lento).',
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
  pt: {movingLayer: 'Normal móvel de 30 anos (deslizar)', movingHelp: 'Zona da normal de 30 anos que termina no ano escolhido (TerraClimate sobre CHELSA; cálculo ao vivo, lento).',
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
  en: {movingLayer: 'Moving 30-year normal (slider)', movingHelp: 'Zone of the 30-year normal ending in the chosen year (TerraClimate on CHELSA; computed live, slow).',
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
    case 'trendT': return trendLayer('btt', 0.5);
    case 'trendP': return trendLayer('log2p', 0.15);
    case 'trendR': return trendLayer('log2ratio', 0.15);
    case 'velocity': return {img: VELOCITY.select('velocity_km_decade').abs().max(0.1).log10(),
                             vis: {min: -1, max: 2, palette: ['fdf0e8', 'f9c4a5', 'f47230', 'b8461a', '6e2810']}};
    case 'mc': return {img: MC.select('p_same_zone'), vis: {min: 0, max: 1, palette: ['eef5fd', '9dc8f7', '338ced', '0e3d7e']}};
    case 'ensemble': return {img: ENSEMBLE.select('entropy_bits'), vis: {min: 0, max: 2, palette: ['fdf0e8', 'f47230', '6e2810']}};
  }
}
var LAYER_KEYS = ['zone', 'movingLayer', 'region', 'belt', 'thermal', 'humidity', 'change', 'trendT', 'trendP', 'trendR', 'velocity',
                  'mc', 'ensemble'];
var PERIOD_LAYERS = ['zone', 'region', 'belt', 'thermal', 'humidity'];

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
