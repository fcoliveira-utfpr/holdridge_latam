/**
 * Parity check of holdridge.js against the published 1991–2020 map (Python, agrometeorologiapy 1.6.0).
 * Reclassifies 20 000 random land pixels from the uploaded inputs (CHELSA normals, DEM, frost days) and prints the
 * share of pixels with the same zone code, region and belt. Expected: 100% (V3 gave 100% with the Python ee port).
 * Run in the Code Editor after gee/upload_assets.py; REPO as in app.js.
 */
var ROOT = 'projects/fcoliveira/assets/holdridge_latam/';
var REPO = 'users/fcoliveira/holdridge_latam:';
var H = require(REPO + 'holdridge.js');
var MONTHS = ['01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12'];

var N = ee.Image(ROOT + 'chelsa_normals_1991_2020');
var T = N.select(MONTHS.map(function (m) { return 'tas_' + m; })).multiply(0.01);
var P = N.select(MONTHS.map(function (m) { return 'pr_' + m; })).multiply(0.1);
var dem = ee.Image(ROOT + 'dem');
var frost = ee.Image(ROOT + 'frost_days_1991_2020').multiply(0.1).gte(0.5);
var lat = ee.Image.pixelLonLat().select('latitude');
var ref = ee.Image(ROOT + 'holdridge_latam_1991_2020').rename(['zona', 'zona_moda3x3', 'id38', 'regiao', 'faixa']);

var js = H.holdridge(T, P, dem, frost, lat).select(['zona', 'regiao', 'faixa'], ['zona_js', 'regiao_js', 'faixa_js']);
var s = ref.select(['zona', 'regiao', 'faixa']).addBands(js).updateMask(ref.select('zona').gt(0))
  .sample({region: ref.geometry(), scale: 1000, numPixels: 20000, seed: 1, geometries: true});
['zona', 'regiao', 'faixa'].forEach(function (b) {
  var eq = s.filter(ee.Filter.equals({leftField: b, rightField: b + '_js'})).size();
  print(b + ': same in % of ' + 'sample', ee.Number(eq).divide(s.size()).multiply(100));
});
print('first mismatches', s.filter(ee.Filter.notEquals({leftField: 'zona', rightField: 'zona_js'})).limit(20));
