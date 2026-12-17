# -*- coding: utf-8 -*-
"""Change of the FAO ecological-zone levels proposed on the Holdridge system (Audebert et al. 2024, Nature
Sustainability, doi 10.1038/s41893-024-01416-5), between 1961–1990 and 1991–2020.

Level III of Audebert et al. is the full classification (our zone code); Level II merges the altitudinal belts into
their latitudinal equivalents, i.e. the 38 hexagons (code // 100). Level I (27 classes, aimed at the IPCC Tier 1
tables) aggregates the hexagons of each row as in their code (github.com/phil-aud/ecological-zoning,
Visualization/LifeZones_Level1_GEZ2023, remap of Level II): rain + wet; moist; dry + very dry; thorn woodland /
thorn steppe + desert scrub (shrubland); desert. In the cool temperate row desert scrub joins the steppe; boreal and
subpolar keep rain/wet, moist, dry scrub / dry tundra, desert; polar and nival are one class.

A Level II change is split by the hexagon's row of biotemperature (thermal) and, with the same row, of
precipitation (hydric).

Input (Release): p05_transitions_latam.csv (zone → zone, km², per country; changes only).
Output (Release): p05c_fao_levels_latam.csv (per country and LATAM: area, % changed at Level III and II, thermal and
hydric part of Level II), p05c_fao_level2_transitions_latam.csv (hexagon → hexagon, km²).
Usage: HOLDRIDGE_DOMAIN=LATAM python p05c_fao_levels.py
"""
import numpy as np
import pandas as pd

import config as C
import release as R
from agrometeorologiapy.en.climate_classification import _HOLDRIDGE_HEXAGONS

DOM = C.DOMAIN.lower()
H = {1: ("Polar desert / nival", 0.0, 0.0, np.nan), **_HOLDRIDGE_HEXAGONS}   # 1: no hexagon of the triangle


def level1(i):
    """Hexagon id → Level I class name (Audebert et al. 2024)."""
    name = H[i][0]
    if i == 1:
        return "Polar"
    row = next(r for r in ("Tropical", "Subtropical", "Warm temperate", "Cool temperate", "Boreal", "Subpolar")
               if name.startswith(r))
    kind = name[len(row) + 1:]
    if kind in ("rain forest", "wet forest", "rain tundra", "wet tundra"):
        return f"{row} rain/wet" + (" tundra" if row == "Subpolar" else " forest")
    if kind.startswith("moist"):
        return f"{row} {kind}"
    if row == "Cool temperate":
        return f"{row} {'desert' if kind == 'desert' else 'steppe'}"
    if row in ("Boreal", "Subpolar"):
        return f"{row} {kind}"
    if kind in ("dry forest", "very dry forest"):
        return f"{row} dry forest"
    return f"{row} {'desert' if kind == 'desert' else 'shrubland'}"


def main():
    t = R.read_csv(f"p05_transitions_{DOM}.csv")
    area = pd.read_csv(C.ROOT / "dados" / f"composicao_{DOM}_1991_2020.csv").groupby("GID_0").area_km2.sum()
    h0, h1 = t.z0 // 100, t.z1 // 100
    bt = lambda h: h.map(lambda i: H[i][1] if i in H else np.nan)  # noqa: E731
    t = t.assign(h0=h0, h1=h1, lvl2=h0 != h1, thermal=(h0 != h1) & (bt(h0) != bt(h1)),
                 l1_0=h0.map(level1), l1_1=h1.map(level1))
    t["lvl1"] = t.l1_0 != t.l1_1
    row = lambda s: s.map(lambda n: "Polar" if n == "Polar" else n.split(" rain")[0].split(" moist")[0]  # noqa: E731
                          .split(" dry")[0].split(" shrubland")[0].split(" desert")[0].split(" steppe")[0])
    t["lvl1_thermal"] = t.lvl1 & (row(t.l1_0) != row(t.l1_1))
    t["hydric"] = t.lvl2 & ~t.thermal
    rows = []
    for g, d in list(t.groupby("GID_0")) + [("LATAM", t)]:
        A = area.sum() if g == "LATAM" else area[g]
        rows.append(dict(GID_0=g, area_km2=A, level3_pct=100 * d.area.sum() / A,
                         level2_pct=100 * d.area[d.lvl2].sum() / A,
                         level1_pct=100 * d.area[d.lvl1].sum() / A,
                         level1_thermal_pct=100 * d.area[d.lvl1_thermal].sum() / A,
                         level2_thermal_pct=100 * d.area[d.thermal].sum() / A,
                         level2_hydric_pct=100 * d.area[d.hydric].sum() / A))
    out = pd.DataFrame(rows).sort_values("level2_pct", ascending=False)
    R.write_csv(out, f"p05c_fao_levels_{DOM}.csv")
    tr = (t[t.lvl2].groupby(["h0", "h1"]).area.sum().sort_values(ascending=False).reset_index())
    tr["from"], tr["to"] = tr.h0.map(lambda i: H[i][0]), tr.h1.map(lambda i: H[i][0])
    tr["kind"] = np.where(tr.h0.map(lambda i: H[i][1]) != tr.h1.map(lambda i: H[i][1]), "thermal", "hydric")
    R.write_csv(tr, f"p05c_fao_level2_transitions_{DOM}.csv")
    t1 = t[t.lvl1].groupby(["l1_0", "l1_1"]).area.sum().sort_values(ascending=False).reset_index()
    R.write_csv(t1, f"p05c_fao_level1_transitions_{DOM}.csv")
    with pd.option_context("display.width", 200, "display.float_format", "{:.1f}".format):
        print(out.to_string(index=False))
        print(tr.head(12).to_string(index=False))
        print(t1.head(12).to_string(index=False))
    print(sorted({level1(i) for i in H}), len({level1(i) for i in H}))


if __name__ == "__main__":
    main()
