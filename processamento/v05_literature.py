# -*- coding: utf-8 -*-
"""V5 (national maps, D12): area shares published for the national Holdridge maps × our 1991–2020 map, per country.

No national map is available as a raster (inventory in mapas_nacionais/inventario.csv), so the comparison uses the
area tables published for them, curated in mapas_nacionais/areas_literatura.csv (sources and caveats per row):
  CRI Bolaños & Watson 1993 · COL Espinal & Montenegro 1963 · BRA Tres et al. 2020 · GTM De la Cruz 1982 (zones);
  ARG Derguy et al. 2019 (region, belt, humidity province and the four largest zones).

Harmonised axes (the national maps name the same thermal row differently: Colombian and Central American
"subtropical" is the frost-free 12–24 °C row, i.e. the tropical premontane belt):
  thermal class T at the site: the region in the basal belt, else the belt (7 ≥ 24 °C; 6 12–24 °C frost-free;
             5 12–24 °C with frost; 4 6–12; 3 3–6; 2 1.5–3; 1 < 1.5). A source class may join several (e.g. "6/7").
  humidity province: lower limit of the PET ratio of the hexagon (16 superarid … 0.125 superhumid; beyond the
             triangle merged into superhumid). Transitions count in the first-named zone.
  harmonised zone: T × humidity province.
Metric: quantity agreement Σ min(p_i, q_i) (%, 100 = same shares; Pontius & Millones 2011 quantity component),
plus the largest differences in percentage points. Nival (no hexagon) is left out of the humidity axis.

Inputs: dados/composicao_latam_1991_2020{variant}.csv (p04), dados/unidades_latam.csv.
Outputs (Release): v05_literature_shares.csv (class shares, both maps), v05_literature_agreement.csv.
Usage: python v05_literature.py [variant]   (e.g. _bthourly, _critline, _1961_1990; default the main map)
"""
import sys

import numpy as np
import pandas as pd

import config as C
import release as R
from agrometeorologiapy.en.climate_classification import _HOLDRIDGE_HEXAGONS

LIT = C.ROOT / "mapas_nacionais" / "areas_literatura.csv"
PROVINCES = {16: "superarid", 8: "perarid", 4: "arid", 2: "semiarid", 1: "subhumid", 0.5: "humid",
             0.25: "perhumid", 0.125: "superhumid"}
REGIONS = {7: "tropical", 6: "subtropical", 5: "warm temperate", 4: "cool temperate", 3: "boreal", 2: "subpolar", 1: "polar"}
BELTS = {0: "basal", 6: "premontane", 5: "lower montane", 4: "montane", 3: "subalpine", 2: "alpine", 1: "nival"}


def ours(variant=""):
    """variant: "" (main), a sensitivity suffix (e.g. "_critline") or "_1961_1990" (reference period map)."""
    name = "composicao_latam_1961_1990.csv" if variant == "_1961_1990" else f"composicao_latam_1991_2020{variant}.csv"
    comp = pd.read_csv(C.ROOT / "dados" / name)
    g = comp.groupby(["GID_0", "codigo"], as_index=False).area_km2.sum()
    g["id38"], g["regiao"], g["faixa"] = g.codigo // 100, g.codigo // 10 % 10, g.codigo % 10
    g["T"] = np.where(g.faixa == 0, g.regiao, g.faixa)
    g["ratio"] = [_HOLDRIDGE_HEXAGONS[i][3] if i in _HOLDRIDGE_HEXAGONS else np.nan for i in g.id38]
    return g


def _tclass(values):
    """Source thermal classes ('7', '6/7', '1/2/3') → dict T → label."""
    out = {}
    for v in values:
        for t in str(v).split("/"):
            out[int(float(t))] = str(v)
    return out


def _shares(s):
    s = s.groupby(level=0).sum()
    return 100 * s / s.sum()


def compare(a, b):
    """a, b: shares (%) by class → agreement and table."""
    t = pd.concat({"published": a, "ours": b}, axis=1).fillna(0)
    t["diff_pp"] = t.ours - t.published
    return float(np.minimum(t.published, t.ours).sum()), t


def main(variant=""):
    lit = pd.read_csv(LIT)
    g = ours(variant)
    rows, agree = [], []

    def record(iso, axis, a, b, note=""):
        q, t = compare(a, b)
        big = t.reindex(t.diff_pp.abs().sort_values(ascending=False).index).head(3)
        agree.append(dict(iso3=iso, axis=axis, classes=len(t), agreement_pct=q,
                          largest_diffs="; ".join(f"{k}: {r.published:.1f}→{r.ours:.1f}" for k, r in big.iterrows()),
                          note=note))
        rows.extend(dict(iso3=iso, axis=axis, cls=k, published_pct=r.published, ours_pct=r.ours, diff_pp=r.diff_pp)
                    for k, r in t.iterrows())

    for iso, L in lit.groupby("iso3"):
        o = g[g.GID_0 == iso]
        z = L[L.nivel == "zona"]
        if len(z):
            tmap = _tclass(z.termica.dropna().unique())
            Lt = z.assign(tc=z.termica.astype(str))
            ot = o.assign(tc=o["T"].map(tmap).fillna("other"))
            record(iso, "thermal", _shares(Lt.set_index("tc").pct), _shares(ot.set_index("tc").area_km2))
            Lh = z.dropna(subset=["razao_etp_min"])
            oh = o.dropna(subset=["ratio"])
            name = lambda r: PROVINCES[min(PROVINCES, key=lambda k: abs(np.log2(k) - np.log2(r)))]  # noqa: E731
            record(iso, "humidity", _shares(Lh.set_index(Lh.razao_etp_min.map(name)).pct),
                   _shares(oh.set_index(oh.ratio.map(name)).area_km2))
            key = lambda tc, r: f"T{tc} {name(r)}"  # noqa: E731
            record(iso, "zone (T × humidity)",
                   _shares(Lh.set_index(pd.Index([key(a, b) for a, b in zip(Lh.termica.astype(str), Lh.razao_etp_min)])).pct),
                   _shares(oh.set_index(pd.Index([key(a, b) for a, b in zip(oh["T"].map(tmap).fillna("other"), oh.ratio)]))
                           .area_km2))
        if iso == "ARG":
            for axis, col, names in (("regiao", "regiao", REGIONS), ("faixa", "faixa", BELTS)):
                a = L[L.nivel == axis].set_index(L[L.nivel == axis].codigo.astype(int).map(names)).pct
                record(iso, {"regiao": "region", "faixa": "belt"}[axis], _shares(a),
                       _shares(o.set_index(o[col].map(names)).area_km2))
            h = L[L.nivel == "umidade"]
            oh = o.dropna(subset=["ratio"])
            record(iso, "humidity", _shares(h.set_index(h.razao_etp_min.map(PROVINCES)).pct),
                   _shares(oh.set_index(oh.ratio.map(PROVINCES)).area_km2))
            for _, r in L[L.nivel == "zona_maior"].iterrows():
                p = 100 * o.loc[o.codigo == int(r.codigo), "area_km2"].sum() / o.area_km2.sum()
                agree.append(dict(iso3=iso, axis=f"zone {r.classe_publicada}", classes=1,
                                  agreement_pct=np.nan, largest_diffs=f"{r.pct:.1f}→{p:.1f}", note="largest zones"))
    sh, ag = pd.DataFrame(rows), pd.DataFrame(agree)
    R.write_csv(sh, f"v05_literature_shares{variant}.csv")
    R.write_csv(ag, f"v05_literature_agreement{variant}.csv")
    with pd.option_context("display.width", 250, "display.max_colwidth", 120, "display.float_format", "{:.1f}".format):
        print(ag.drop(columns="note").to_string(index=False))
        print()
        print(sh[sh.axis.isin(["thermal", "humidity", "region", "belt"])].to_string(index=False))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "")
