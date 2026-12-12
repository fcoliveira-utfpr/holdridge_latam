/**
 * Full Holdridge classification (life zone, latitudinal region, altitudinal belt) in Earth Engine.
 * Line-by-line JavaScript port of processamento/holdridge_ee.py, which matches agrometeorologiapy 1.6.0
 * (hex_method 'bands', frost given, fuzzy rule) at 100% of 10 000 points (V3, v03_gee_parity.py).
 *
 * holdridge(T, P, elev, frost, lat, options) -> ee.Image with bands
 *   zona (id38*100 + region*10 + belt), id38, regiao, faixa, biotemperatura, razao_ETP, bt_termica, bt0c
 * T, P: 12-band images (°C, mm/month); elev (m); frost (1 = frost, 0 = none); lat (degrees).
 * options: {fuzzy: true, regionBy: 'corrected' | 'thermal', correctionThreshold: 24}
 */
var PET_FACTOR = 58.93;
var CRITICAL_LINE = 12 * Math.sqrt(2);
var LAPSE = 6.0;
var REGION_LIMITS = [1.5, 3.0, 6.0, 12.0, 24.0];
var FUZZY_LIMITS_BANDS = [1.68, 3.36, 6.72, 13.44, 24.0];

// Non-subtropical hexagons in the library's order (argmin keeps the first): [id, P_min, PET-ratio_min]
var HEX = [
  [2, 62.5, 1], [3, 125, 0.5], [4, 250, 0.25], [5, 500, 0.125],
  [6, 62.5, 2], [7, 125, 1], [8, 250, 0.5], [9, 500, 0.25], [10, 1000, 0.125],
  [11, 62.5, 4], [12, 125, 2], [13, 250, 1], [14, 500, 0.5], [15, 1000, 0.25], [16, 2000, 0.125],
  [17, 62.5, 8], [18, 125, 4], [19, 250, 2], [20, 500, 1], [21, 1000, 0.5], [22, 2000, 0.25], [23, 4000, 0.125],
  [31, 62.5, 16], [32, 125, 8], [33, 250, 4], [34, 500, 2], [35, 1000, 1], [36, 2000, 0.5], [37, 4000, 0.25],
  [38, 8000, 0.125]
];

function rowOf(k) {
  return k <= 5 ? 2 : k <= 10 ? 3 : k <= 16 ? 4 : k <= 23 ? 5 : k <= 30 ? 6 : 7;
}

function log2(x) {
  return Math.log(x) / Math.LN2;
}

// 1 + number of limits <= bt (np.digitize); 6 -> 7 (tropical); 5 and not warm -> 6 (subtropical)
function row(bt, limits, warm) {
  var r = ee.Image(1);
  limits.forEach(function (L) { r = r.add(bt.gte(L)); });
  r = r.where(r.eq(6), 7);
  return r.where(r.eq(5).and(warm.not()), 6);
}

function mean12(img) {
  return img.reduce(ee.Reducer.mean());
}

function in56(im) {
  return im.eq(5).or(im.eq(6));
}

exports.holdridge = function (T, P, elev, frost, lat, options) {
  options = options || {};
  var fuzzy = options.fuzzy !== false;
  var regionBy = options.regionBy || 'corrected';
  var thr = options.correctionThreshold === undefined ? 24.0 : options.correctionThreshold;
  T = ee.Image(T).toDouble();
  P = ee.Image(P).toDouble();
  var alat = ee.Image(lat).abs().toDouble();
  frost = ee.Image(frost).neq(0);

  // corrected biotemperature (Holdridge 1967): PET and PET ratio
  var corr = alat.multiply(0.03).multiply(T.subtract(24).pow(2)).where(T.lte(thr), 0);
  var tb = T.subtract(corr);
  var biotemp = mean12(tb.where(tb.lt(0).or(tb.gt(30)), 0));

  var t0 = T.add(ee.Image(elev).toDouble().multiply(LAPSE / 1000));
  var btThermal = mean12(T.clamp(0, 30));
  var bt0Thermal = mean12(t0.clamp(0, 30));
  var bt0c;
  if (regionBy === 'corrected') {
    var t = t0.max(0);
    var a = alat.multiply(0.03);
    var xPeak = ee.Image(1).divide(a.max(1e-12).multiply(2));
    var x = t.subtract(24).max(0).min(xPeak);
    var f = t.where(t.gt(24), x.pow(2).multiply(a).multiply(-1).add(x).add(24));
    bt0c = mean12(f.clamp(0, 30));
  } else {
    bt0c = bt0Thermal;
  }

  var limits0 = fuzzy ? FUZZY_LIMITS_BANDS : REGION_LIMITS;
  var rowThermal = row(btThermal, REGION_LIMITS, frost);
  var row0 = row(bt0c, limits0, frost);
  var region = row0.max(rowThermal.min(row(bt0c, REGION_LIMITS, frost)));
  var rowBelt = row(btThermal, REGION_LIMITS, btThermal.lt(CRITICAL_LINE).or(frost));
  rowBelt = rowBelt.where(in56(region).and(in56(rowBelt)), region);
  var rowHex = rowBelt.min(region);
  var belt = rowBelt.where(rowBelt.gte(region), 0);
  var subtropical = rowHex.eq(6);

  var pAnnual = P.reduce(ee.Reducer.sum());
  var pet = biotemp.multiply(PET_FACTOR);
  var pSafe = pAnnual.max(1);
  var ratio = pet.divide(pSafe);
  var lp = pSafe.log().divide(Math.LN2);
  var lr = ratio.max(1e-6).log().divide(Math.LN2);
  var hrow = rowHex.where(rowHex.eq(6), 5);
  var bestD = ee.Image(1e300);
  var bestId = ee.Image(0);
  HEX.forEach(function (h) {
    var cp = log2(h[1]) + 0.5;
    var cr = log2(h[2]) + 0.5;
    var d = lp.subtract(cp).pow(2).add(lr.subtract(cr).pow(2));
    d = d.where(hrow.neq(rowOf(h[0])), 1e300);
    var upd = d.lt(bestD);
    bestId = bestId.where(upd, h[0]);
    bestD = bestD.where(upd, d);
  });
  var zone = bestId.where(bestId.gte(17).and(bestId.lte(23)).and(subtropical), bestId.add(7));
  zone = zone.where(rowHex.eq(1), 1);
  var code = zone.multiply(100).add(region.multiply(10)).add(belt);
  return ee.Image.cat([code.rename('zona'), zone.rename('id38'), region.rename('regiao'), belt.rename('faixa'),
                       biotemp.rename('biotemperatura'), ratio.rename('razao_ETP'),
                       btThermal.rename('bt_termica'), bt0c.rename('bt0c')]).toDouble();
};

exports.PET_FACTOR = PET_FACTOR;
