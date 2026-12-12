# -*- coding: utf-8 -*-
"""V5b (review round 1, R7): null references for the quantity agreement with the national maps.

Quantity agreement Σ min(p_i, q_i) depends only on the two class distributions, so it needs a baseline before
63–97% can be read as good or poor. For each country and axis of V5 (same harmonisation, same published shares):
  dominant     all the area in the most frequent class of our map in that country
  uniform      equal shares over the classes of the comparison table
  continental  the distribution of our map over all of Latin America, harmonised the same way (tests whether the
               map carries country-specific information beyond the continental composition)
  ours         the main 1991–2020 map (V5)
Outputs (Release): v05b_null_agreement.csv.
Usage: HOLDRIDGE_DOMAIN=LATAM python v05b_null.py
"""
import numpy as np
import pandas as pd

import release as R
import v05_literature as V


def main():
    lit = pd.read_csv(V.LIT)
    g = V.ours("")
    sh = R.read_csv("v05_literature_shares.csv")
    out = []

    def add(iso, axis, kind, a, b):
        q, _ = V.compare(a, b)
        out.append(dict(iso3=iso, axis=axis, reference=kind, agreement_pct=q))

    name = lambda r: V.PROVINCES[min(V.PROVINCES, key=lambda k: abs(np.log2(k) - np.log2(r)))]  # noqa: E731
    for iso, L in lit.groupby("iso3"):
        o_all = g.copy()
        z = L[L.nivel == "zona"]
        if len(z):
            tmap = V._tclass(z.termica.dropna().unique())
            Lt = z.assign(tc=z.termica.astype(str))
            ot = o_all.assign(tc=o_all["T"].map(tmap).fillna("other"))
            add(iso, "thermal", "continental", V._shares(Lt.set_index("tc").pct), V._shares(ot.set_index("tc").area_km2))
            Lh = z.dropna(subset=["razao_etp_min"])
            oh = o_all.dropna(subset=["ratio"])
            add(iso, "humidity", "continental", V._shares(Lh.set_index(Lh.razao_etp_min.map(name)).pct),
                V._shares(oh.set_index(oh.ratio.map(name)).area_km2))
            key = lambda tc, r: f"T{tc} {name(r)}"  # noqa: E731
            add(iso, "zone (T × humidity)", "continental",
                V._shares(Lh.set_index(pd.Index([key(a, b) for a, b in zip(Lh.termica.astype(str), Lh.razao_etp_min)])).pct),
                V._shares(oh.set_index(pd.Index([key(a, b) for a, b in zip(oh["T"].map(tmap).fillna("other"), oh.ratio)]))
                          .area_km2))
        if iso == "ARG":
            for axis, col, names in (("regiao", "regiao", V.REGIONS), ("faixa", "faixa", V.BELTS)):
                a = L[L.nivel == axis].set_index(L[L.nivel == axis].codigo.astype(int).map(names)).pct
                add(iso, {"regiao": "region", "faixa": "belt"}[axis], "continental", V._shares(a),
                    V._shares(o_all.set_index(o_all[col].map(names)).area_km2))
            h = L[L.nivel == "umidade"]
            oh = o_all.dropna(subset=["ratio"])
            add(iso, "humidity", "continental", V._shares(h.set_index(h.razao_etp_min.map(V.PROVINCES)).pct),
                V._shares(oh.set_index(oh.ratio.map(V.PROVINCES)).area_km2))
    # dominant and uniform from the V5 share tables; ours for reference
    for (iso, axis), t in sh.groupby(["iso3", "axis"]):
        pub = t.set_index("cls").published_pct
        dom = t.loc[t.ours_pct.idxmax(), "cls"]
        out.append(dict(iso3=iso, axis=axis, reference="dominant", agreement_pct=float(pub.get(dom, 0.0))))
        k = (pub > 0).sum() if (pub > 0).sum() else len(pub)
        out.append(dict(iso3=iso, axis=axis, reference="uniform",
                        agreement_pct=float(np.minimum(pub, 100.0 / max(k, 1)).sum())))
        out.append(dict(iso3=iso, axis=axis, reference="ours",
                        agreement_pct=float(np.minimum(t.published_pct, t.ours_pct).sum())))
    d = pd.DataFrame(out)
    # ARG humidity is computed twice in V5 (zone table and province table); keep the province table (last)
    d = d.drop_duplicates(["iso3", "axis", "reference"], keep="last")
    R.write_csv(d, "v05b_null_agreement.csv")
    wide = d.pivot_table(index=["iso3", "axis"], columns="reference", values="agreement_pct")
    with pd.option_context("display.width", 200, "display.float_format", "{:.1f}".format):
        print(wide[["ours", "continental", "dominant", "uniform"]].to_string())


if __name__ == "__main__":
    main()
