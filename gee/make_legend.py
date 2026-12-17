# -*- coding: utf-8 -*-
"""Writes gee/legend.js (and the same content as dados/legendas.json for the site): the zone codes of the maps (main 1991–2020, 1961–1990 and the V8 variants), their colour
(the 2-D palette of figuras/f02_results.py: hue = humidity province, lightness = thermal class) and names in
ES · PT · EN, plus the legends of the axes. Run after a new map changes the set of codes:
    .venv/bin/python gee/make_legend.py
"""
import glob
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "figuras"))
sys.path.insert(0, str(ROOT / "processamento"))
from f02_results import PROV, PROV_HUE, TNAME, axes_of, zone_rgb  # noqa: E402
from agrometeorologiapy.en.climate_classification import HOLDRIDGE_TYPES, _HOLDRIDGE_REGION_OF_ZONE  # noqa: E402
from p05c_fao_levels import level1  # noqa: E402

REGION = {"es": {1: "polar", 2: "subpolar", 3: "boreal", 4: "templado frío", 5: "templado cálido", 6: "subtropical",
                 7: "tropical"},
          "pt": {1: "polar", 2: "subpolar", 3: "boreal", 4: "temperado frio", 5: "temperado quente", 6: "subtropical",
                 7: "tropical"},
          "en": {1: "polar", 2: "subpolar", 3: "boreal", 4: "cool temperate", 5: "warm temperate", 6: "subtropical",
                 7: "tropical"}}
BELT = {"es": {0: "basal", 1: "nival", 2: "alpino", 3: "subalpino", 4: "montano", 5: "montano bajo", 6: "premontano"},
        "pt": {0: "basal", 1: "nival", 2: "alpino", 3: "subalpino", 4: "montano", 5: "montano baixo", 6: "premontano"},
        "en": {0: "basal", 1: "nival", 2: "alpine", 3: "subalpine", 4: "montane", 5: "lower montane", 6: "premontane"}}
TYPE_ES = {"desert": "desierto", "dry tundra": "tundra seca", "moist tundra": "tundra húmeda",
           "wet tundra": "tundra muy húmeda", "rain tundra": "tundra pluvial", "dry scrub": "matorral seco",
           "moist forest": "bosque húmedo", "wet forest": "bosque muy húmedo", "rain forest": "bosque pluvial",
           "desert scrub": "matorral desértico", "steppe": "estepa", "thorn steppe": "estepa espinosa",
           "dry forest": "bosque seco", "thorn woodland": "monte espinoso", "very dry forest": "bosque muy seco"}
PROV_I18N = {"es": ["superárido", "perárido", "árido", "semiárido", "subhúmedo", "húmedo", "perhúmedo", "superhúmedo"],
             "pt": ["superárido", "perárido", "árido", "semiárido", "sub-úmido", "úmido", "per-úmido", "super-úmido"],
             "en": PROV}
TNAME_I18N = {"es": {7: "T7 tropical", 6: "T6 subtropical / premontano", 5: "T5 templado cálido / montano bajo",
                     4: "T4 templado frío / montano", 3: "T3 boreal / subalpino", 2: "T2 subpolar / alpino",
                     1: "T1 polar / nival"},
              "pt": {7: "T7 tropical", 6: "T6 subtropical / premontano", 5: "T5 temperado quente / montano baixo",
                     4: "T4 temperado frio / montano", 3: "T3 boreal / subalpino", 2: "T2 subpolar / alpino",
                     1: "T1 polar / nival"},
              "en": TNAME}


# FAO Level I (Audebert et al. 2024): row of biotemperature + kind; ranks for the change by kind in the app
FAO_ROW = {"Tropical": 7, "Subtropical": 6, "Warm temperate": 5, "Cool temperate": 4, "Boreal": 3, "Subpolar": 2,
           "Polar": 1}
FAO_KIND_WET = {"rain/wet forest": 5, "rain/wet tundra": 5, "moist forest": 4, "moist tundra": 4, "dry forest": 3,
                "dry scrub": 3, "dry tundra": 3, "shrubland": 2, "steppe": 2, "desert": 1, "": 0}
FAO_ROW_I18N = {"es": {"Tropical": "Tropical", "Subtropical": "Subtropical", "Warm temperate": "Templado cálido",
                       "Cool temperate": "Templado frío", "Boreal": "Boreal", "Subpolar": "Subpolar", "Polar": "Polar"},
                "pt": {"Tropical": "Tropical", "Subtropical": "Subtropical", "Warm temperate": "Temperado quente",
                       "Cool temperate": "Temperado frio", "Boreal": "Boreal", "Subpolar": "Subpolar", "Polar": "Polar"}}
FAO_KIND_I18N = {"es": {"rain/wet forest": "bosque pluvial / muy húmedo", "rain/wet tundra": "tundra pluvial / muy húmeda",
                        "moist forest": "bosque húmedo", "moist tundra": "tundra húmeda", "dry forest": "bosque seco",
                        "dry scrub": "matorral seco", "dry tundra": "tundra seca", "shrubland": "matorral",
                        "steppe": "estepa", "desert": "desierto"},
                 "pt": {"rain/wet forest": "floresta pluvial / muito úmida", "rain/wet tundra": "tundra pluvial / muito úmida",
                        "moist forest": "floresta úmida", "moist tundra": "tundra úmida", "dry forest": "floresta seca",
                        "dry scrub": "arbustal seco", "dry tundra": "tundra seca", "shrubland": "arbustal",
                        "steppe": "estepe", "desert": "deserto"}}


def _fao1_split(name):
    """'Warm temperate moist forest' → ('Warm temperate', 'moist forest')."""
    row = max((r for r in FAO_ROW if name.startswith(r)), key=len)
    return row, name[len(row):].strip()


def _fao1_name(name, lang):
    if lang == "en":
        return name
    row, kind = _fao1_split(name)
    r = FAO_ROW_I18N[lang][row]
    return r if not kind else f"{r}, {FAO_KIND_I18N[lang][kind]}"


def _es(code):
    id38, reg, belt = code // 100, code // 10 % 10, code % 10
    r = REGION["es"][reg]
    if belt == 1:
        return f"Nival {r}"
    if id38 == 1:
        return "Desierto polar"
    t = TYPE_ES[HOLDRIDGE_TYPES[id38]]
    # as the library: the basal name is the hexagon's own (its region); a belt name uses the region of the site
    name = f"{t} {REGION['es'][_HOLDRIDGE_REGION_OF_ZONE[id38]]}" if belt == 0 else f"{t} {BELT['es'][belt]} {r}"
    return name[0].upper() + name[1:]


def main():
    leg = pd.concat([pd.read_csv(f) for f in glob.glob(str(ROOT / "dados" / "legenda_zonas_latam*.csv"))])
    leg = leg.drop_duplicates("codigo").sort_values("codigo")
    codes = leg.codigo.to_numpy()
    rgb = zone_rgb(codes[None, :])[0]
    hexes = ["%02x%02x%02x" % tuple(int(round(255 * c)) for c in px) for px in rgb]
    T, H = axes_of(codes)
    l1 = [level1(int(c) // 100) for c in codes]
    classes = sorted(set(l1), key=lambda n: (-FAO_ROW[_fao1_split(n)[0]], -FAO_KIND_WET[_fao1_split(n)[1]]))
    l1_idx = np.array([classes.index(n) for n in l1])
    basal = codes % 10 == 0
    l1_rgb = [rgb[(l1_idx == k) & basal].mean(0) if ((l1_idx == k) & basal).any() else rgb[l1_idx == k].mean(0)
              for k in range(len(classes))]
    out = {
        "codes": [int(c) for c in codes],
        "colors": hexes,
        "names": {"es": [_es(int(c)) for c in codes], "pt": leg.classe_pt.tolist(), "en": leg.classe_en.tolist()},
        "thermal": [int(t) for t in T],
        "humidity": [int(h) for h in H],
        "region": {k: {str(i): v for i, v in d.items()} for k, d in REGION.items()},
        "belt": {k: {str(i): v for i, v in d.items()} for k, d in BELT.items()},
        "provinces": PROV_I18N,
        "provinceColors": [c.lstrip("#") for c in PROV_HUE],
        "thermalNames": {lg: {str(k): v for k, v in d.items()} for lg, d in TNAME_I18N.items()},
        "fao1": [int(i) for i in l1_idx],
        "fao1Names": {lg: [_fao1_name(n, lg) for n in classes] for lg in ("es", "pt", "en")},
        "fao1Colors": ["%02x%02x%02x" % tuple(int(round(255 * c)) for c in px) for px in l1_rgb],
        "fao1Row": [FAO_ROW[_fao1_split(n)[0]] for n in classes],
        "fao1Wet": [FAO_KIND_WET[_fao1_split(n)[1]] for n in classes],
    }
    js = ("/** Generated by gee/make_legend.py from dados/legenda_zonas_latam*.csv: do not edit by hand. */\n"
          f"exports.legend = {json.dumps(out, ensure_ascii=False, indent=1)};\n")
    (ROOT / "gee" / "legend.js").write_text(js, encoding="utf-8")
    # the same legend for the site (index.html, mapa.html)
    (ROOT / "dados" / "legendas.json").write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")),
                                                  encoding="utf-8")
    print(f"gee/legend.js and dados/legendas.json: {len(codes)} zone codes")


if __name__ == "__main__":
    main()
