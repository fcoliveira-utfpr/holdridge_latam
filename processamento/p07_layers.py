# -*- coding: utf-8 -*-
"""Map layers for the site (mapa.html): PNG in Web Mercator with transparency, plus dados/camadas.json.

Display layers (palette PNG, nearest neighbour, the 1 km maps read at 1/FAC through the mode overviews):
  zona_1991_2020, zona_1961_1990 (zona_moda3x3), regiao, faixa, termica, umidade (1991–2020),
  mudanca (kind of change 1961–90 → 1991–2020, as p05), tend_btt and tend_p (Sen per decade 1981–2024, only
  FDR-significant cells coloured), mc (V9 probability of the zone), velocidade (|climate velocity|, log classes).
Query layers (not shown): codigo_1991_2020 and codigo_1961_1990 carry the zone code as R*256 + G, so a click on the
  map gives the exact code (zones with the same thermal class and province share a colour in the display palette).
Usage: HOLDRIDGE_DOMAIN=LATAM python p07_layers.py
"""
import json

import numpy as np
import rasterio
from PIL import Image
from rasterio.enums import Resampling
from rasterio.transform import array_bounds
from rasterio.warp import calculate_default_transform, reproject, transform_bounds

import config as C
import release as R
from p05_change import _axes

DOM = C.DOMAIN.lower()
FAC = 3
OUT = C.ROOT / "dados" / "camadas"
LEG = json.loads((C.ROOT / "dados" / "legendas.json").read_text(encoding="utf-8"))
CHANGE = {1: ("e9e9e9", {"es": "sin cambio", "pt": "sem mudança", "en": "unchanged"}),
          2: ("d6452b", {"es": "más cálida", "pt": "mais quente", "en": "warmer"}),
          3: ("2b6fd6", {"es": "más fría", "pt": "mais fria", "en": "colder"}),
          4: ("c08a2d", {"es": "más seca", "pt": "mais seca", "en": "drier"}),
          5: ("2a9d8f", {"es": "más húmeda", "pt": "mais úmida", "en": "wetter"}),
          6: ("6f6f6f", {"es": "otro (región ↔ piso)", "pt": "outra (região ↔ faixa)", "en": "other (region ↔ belt)"})}
REGION_COLORS = ["191919", "3b3b6b", "0e3d7e", "2370cd", "6aabf1", "f2c14e", "d6452b"]       # 1..7 (as app.js)
BELT_COLORS = ["e8e0c8", "191919", "5a3e8e", "0e3d7e", "2370cd", "6aabf1", "cce3fd"]          # 0..6
THERMAL_COLORS = ["191919", "5a3e8e", "0e3d7e", "2370cd", "6aabf1", "f2c14e", "d6452b"]      # 1..7
DIVERG = ["0e3d7e", "257de0", "9dc8f7", "efefef", "f6b4b4", "ec4647", "a8282a"]
NS = "dcdcdc"   # not significant


def _hex(h):
    h = h.lstrip("#")
    return [int(h[i:i + 2], 16) for i in (0, 2, 4)]


def _read(name, band, shape):
    with rasterio.Env(**R.GDAL_ENV), rasterio.open(R.vsi(name)) as s:
        x = R.retry(s.read, band, out_shape=shape, resampling=Resampling.nearest)
        nd = s.nodata
    x = x.astype("float64")
    if nd is not None and not np.isnan(nd):
        x[x == nd] = np.nan
    return x


class Grid:
    def __init__(self):
        with rasterio.open(R.vsi(f"limites_{DOM}.tif")) as s:
            self.H, self.W, tr = s.height, s.width, s.transform
        self.sh = (int(np.ceil(self.H / FAC)), int(np.ceil(self.W / FAC)))
        self.tr = tr * tr.scale(self.W / self.sh[1], self.H / self.sh[0])
        w, s_, e, n = array_bounds(*self.sh, self.tr)
        dtr, w0, h0 = calculate_default_transform("EPSG:4326", "EPSG:3857", self.sh[1], self.sh[0], w, s_, e, n)
        self.dw, self.dh = self.sh[1], int(round(h0 * self.sh[1] / w0))
        self.dtr, self.dw, self.dh = calculate_default_transform("EPSG:4326", "EPSG:3857", self.sh[1], self.sh[0],
                                                                 w, s_, e, n, dst_width=self.dw, dst_height=self.dh)
        lo0, la0, lo1, la1 = transform_bounds("EPSG:3857", "EPSG:4326", *array_bounds(self.dh, self.dw, self.dtr))
        self.bounds = [[la0, lo0], [la1, lo1]]
        self.land = _read(f"limites_{DOM}.tif", 1, self.sh) > 0

    def merc(self, g, dtype):
        out = np.zeros((self.dh, self.dw), dtype)
        reproject(g.astype(dtype), out, src_transform=self.tr, src_crs="EPSG:4326", dst_transform=self.dtr,
                  dst_crs="EPSG:3857", resampling=Resampling.nearest, src_nodata=0, dst_nodata=0)
        return out


def save_palette(G, key, idx, colors, legend=None):
    """idx: uint8 class index (0 = transparent); colors: {index: hex}."""
    m = G.merc(np.where(G.land, idx, 0), np.uint8)
    pal = [0, 0, 0] * 256
    for i, c in colors.items():
        pal[3 * i:3 * i + 3] = _hex(c)
    img = Image.fromarray(m, mode="P")
    img.putpalette(pal)
    f = OUT / f"{key}.png"
    img.save(f, optimize=True, transparency=0)
    print(f"{key}: {G.dw}x{G.dh}, {f.stat().st_size / 1e6:.2f} MB", flush=True)
    return {"png": f"dados/camadas/{key}.png", "limites": G.bounds, **({"legenda": legend} if legend else {})}


def save_code(G, key, code):
    m = G.merc(np.where(G.land, np.nan_to_num(code), 0), np.uint16)
    rgb = np.zeros((G.dh, G.dw, 4), np.uint8)
    rgb[..., 0], rgb[..., 1], rgb[..., 3] = m >> 8, m & 255, np.where(m > 0, 255, 0)
    f = OUT / f"{key}.png"
    Image.fromarray(rgb, mode="RGBA").save(f, optimize=True)
    print(f"{key}: {f.stat().st_size / 1e6:.2f} MB", flush=True)
    return {"png": f"dados/camadas/{key}.png", "limites": G.bounds, "consulta": True}


def classed(x, edges):
    """1 + bin of x in edges (len(edges)+1 classes); 0 where NaN."""
    return np.where(np.isfinite(x), 1 + np.digitize(np.nan_to_num(x), edges), 0)


def _ranges(edges, fmt):
    lab = [f"< {fmt(edges[0])}"] + [f"{fmt(a)} – {fmt(b)}" for a, b in zip(edges[:-1], edges[1:])]
    return lab + [f"≥ {fmt(edges[-1])}"]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    G = Grid()
    codes = np.array(LEG["codes"])
    pos = {int(c): i + 1 for i, c in enumerate(codes)}
    lut = np.zeros(10000, np.uint8)
    for c, i in pos.items():
        lut[c] = i
    zone_colors = {i + 1: c for i, c in enumerate(LEG["colors"])}
    cam = {}
    z = {}
    for p in ("1991_2020", "1961_1990"):
        z[p] = np.nan_to_num(_read(f"holdridge_{DOM}_{p}.tif", 2, G.sh)).astype(np.int64)
        cam["zona_" + p] = save_palette(G, "zona_" + p, lut[z[p]], zone_colors)
        cam["codigo_" + p] = save_code(G, "codigo_" + p, z[p])
    z1, z0 = z["1991_2020"], z["1961_1990"]
    T, Hm, reg, belt = _axes(z1)
    ok = z1 > 0
    cam["regiao"] = save_palette(G, "regiao", np.where(ok, reg, 0),
                                 {k: REGION_COLORS[k - 1] for k in range(1, 8)},
                                 {str(k): {"cor": REGION_COLORS[k - 1], "nome": {lg: LEG["region"][lg][str(k)]
                                                                                for lg in ("es", "pt", "en")}}
                                  for k in range(7, 0, -1)})
    cam["faixa"] = save_palette(G, "faixa", np.where(ok, belt + 1, 0), {k + 1: BELT_COLORS[k] for k in range(7)},
                                {str(k + 1): {"cor": BELT_COLORS[k], "nome": {lg: LEG["belt"][lg][str(k)]
                                                                              for lg in ("es", "pt", "en")}}
                                 for k in (0, 6, 5, 4, 3, 2, 1)})
    cam["termica"] = save_palette(G, "termica", np.where(ok, T, 0), {k: THERMAL_COLORS[k - 1] for k in range(1, 8)},
                                  {str(k): {"cor": THERMAL_COLORS[k - 1],
                                            "nome": {lg: LEG["thermalNames"][lg][str(k)] for lg in ("es", "pt", "en")}}
                                   for k in range(7, 0, -1)})
    # humidity province index 0..7 from log2 of the hexagon's lower PET-ratio limit (4 = superarid … −3 = superhumid)
    prov = np.where(np.isfinite(Hm), 4 - np.nan_to_num(Hm), -1).astype(int)
    cam["umidade"] = save_palette(G, "umidade", np.where(ok & (prov >= 0), prov + 1, 0),
                                  {k + 1: LEG["provinceColors"][k] for k in range(8)},
                                  {str(k + 1): {"cor": LEG["provinceColors"][k],
                                                "nome": {lg: LEG["provinces"][lg][k] for lg in ("es", "pt", "en")}}
                                   for k in range(8)})
    T0, H0, _, _ = _axes(z0)
    dh = np.nan_to_num(Hm - H0)
    k = np.full(z1.shape, 6)
    k[z0 == z1] = 1
    ch = z0 != z1
    k[ch & (T > T0)] = 2
    k[ch & (T < T0)] = 3
    same = ch & (T == T0)
    k[same & (dh > 0)] = 4
    k[same & (dh < 0)] = 5
    k[(z0 == 0) | (z1 == 0)] = 0
    cam["mudanca"] = save_palette(G, "mudanca", k, {i: c for i, (c, _) in CHANGE.items()},
                                  {str(i): {"cor": c, "nome": n} for i, (c, n) in CHANGE.items()})

    # trends (0.1°) and coarse layers, resampled to the display grid
    with rasterio.open(R.vsi(f"p09_trends_{DOM}_1981_2024.tif")) as s:
        desc = list(s.descriptions)
    ns = {"es": "no significativa (FDR)", "pt": "não significativa (FDR)", "en": "not significant (FDR)"}
    for key, var, edges, rev in (("tend_btt", "btt", [-0.3, -0.1, -0.02, 0.02, 0.1, 0.3], True),
                                 ("tend_p", "log2p", [-0.12, -0.06, -0.02, 0.02, 0.06, 0.12], False)):
        sen = _read(f"p09_trends_{DOM}_1981_2024.tif", desc.index(f"{var}_sen_per_decade") + 1, G.sh)
        fdr = _read(f"p09_trends_{DOM}_1981_2024.tif", desc.index(f"{var}_fdr_q0.1") + 1, G.sh) == 1
        pal = DIVERG[::-1] if rev else DIVERG
        cls = np.where(np.isfinite(sen), np.where(fdr, classed(sen, edges), 8), 0)
        fmt = (lambda v: f"{v:+.2f}") if var == "btt" else (lambda v: f"{100 * (2 ** v - 1):+.0f}%")
        labs = _ranges(edges, fmt)
        leg = {str(i + 1): {"cor": pal[i], "nome": {lg: labs[i] for lg in ("es", "pt", "en")}} for i in range(7)}
        leg["8"] = {"cor": NS, "nome": ns}
        cam[key] = save_palette(G, key, np.where(G.land, cls, 0), {**{i + 1: pal[i] for i in range(7)}, 8: NS}, leg)
    mc = _read(f"v09_map_prob_{DOM}.tif", 1, G.sh)
    e = [0.4, 0.55, 0.7, 0.85]
    pal = ["f6b4b4", "f9dcc4", "e8f1fb", "9dc8f7", "1b64be"]
    labs = _ranges(e, lambda v: f"{v:.2f}")
    cam["mc"] = save_palette(G, "mc", np.where(G.land, classed(mc, e), 0), {i + 1: pal[i] for i in range(5)},
                             {str(i + 1): {"cor": pal[i], "nome": {lg: labs[i] for lg in ("es", "pt", "en")}}
                              for i in range(5)})
    v = np.abs(_read(f"p09c_velocity_{DOM}.tif", 1, G.sh))
    e = [1, 3, 10, 30]
    pal = ["fdf0e8", "f9c4a5", "f47230", "b8461a", "6e2810"]
    labs = _ranges(e, lambda x: f"{x:g} km")
    cam["velocidade"] = save_palette(G, "velocidade", np.where(G.land, classed(v, e), 0),
                                     {i + 1: pal[i] for i in range(5)},
                                     {str(i + 1): {"cor": pal[i], "nome": {lg: labs[i] for lg in ("es", "pt", "en")}}
                                      for i in range(5)})
    (C.ROOT / "dados" / "camadas.json").write_text(json.dumps(cam, ensure_ascii=False, indent=1), encoding="utf-8")
    tot = sum(f.stat().st_size for f in OUT.glob("*.png")) / 1e6
    print(f"total {tot:.1f} MB")


if __name__ == "__main__":
    main()
