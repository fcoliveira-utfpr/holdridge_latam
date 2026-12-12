# -*- coding: utf-8 -*-
"""Atlas of the site (index.html, section Atlas): continental figures in Spanish, Portuguese and English and
atlas/atlas.json with their captions (numbers computed from the data, in the three languages).

Figures (atlas/<lang>/<name>.png):
  fig_zonas            life zones 1991–2020 (2-D palette, thermal × humidity matrix) and the largest zones
  fig_ejes             the axes: latitudinal region, altitudinal belt, thermal class, humidity province
  fig_cambio           zones 1961–1990, kind of change 1961–90 → 1991–2020 and the change per country
  fig_composicion      composition of each country by thermal class and humidity province (1991–2020)
  fig_tendencias       Sen slope 1981–2024 of the thermal biotemperature and of log₂ P (FDR-significant)
  fig_velocidad        climate velocity and the ascent of the montane belts (Andes, Mexico & Central America)
  fig_incertidumbre    Monte Carlo probability of the zone (V9) and entropy across climate products (V4)
  fig_normales         moving 30-year normals 1930–2024: area in another zone than 1961–1990, time of emergence
Inputs: Release (maps, p05, p09*), dados/atlas_paises.csv and dados/composicao_unidades.json (p06_units.py).
Usage: .venv/bin/python figuras/f03_atlas.py [name ...]
"""
import json
import os
import sys
from pathlib import Path

os.environ.setdefault("HOLDRIDGE_DOMAIN", "LATAM")
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "processamento"))

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.colors import ListedColormap, LogNorm, TwoSlopeNorm  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

import f01_exploratory as F  # noqa: E402
import f02_results as G  # noqa: E402
import release as R  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
ATLAS = ROOT / "atlas"
LANGS = ("es", "pt", "en")
LEG = json.loads((ROOT / "dados" / "legendas.json").read_text(encoding="utf-8"))
CAPTIONS = {}

TX = {
    "es": dict(src="CHELSA V2.1 · ClimaTec LATAM", area="del área", zones91="Zonas de vida de Holdridge, 1991–2020",
               zones61="Zonas de vida, 1961–1990 (método delta)", matrix="clase térmica × humedad",
               largest="Zonas más extensas (% del área)", region="Región latitudinal", belt="Piso altitudinal",
               thermal="Clase térmica", humidity="Provincia de humedad",
               change="Cambio 1961–1990 → 1991–2020", by_country="% del área que cambió de zona, por país",
               any="cualquier cambio", warmer="más cálida", colder="más fría", drier="más seca", wetter="más húmeda",
               unchanged="sin cambio", other="otro (región ↔ piso)", trend_bt="Biotemperatura térmica",
               trend_p="Precipitación anual", per_dec="por década", ns="rayado = no significativo (FDR q 0,10)",
               velocity="Velocidad climática |v| (km por década)", elev="elevación mediana (m)",
               shift="desplazamiento (m por década)", lat="latitud (°)", dashed="1961–90 (trazos) y 1991–2020",
               mc="Probabilidad de mantener la zona (Monte Carlo, 100 realizaciones)",
               ent="Entropía entre productos climáticos (bits)", window="último año de la ventana de 30 años",
               other_zone="área en otra zona que en 1961–1990 (%)", emergence="año de emergencia",
               not_emerged="gris = sin emergencia", comp_t="por clase térmica", comp_h="por provincia de humedad",
               andes="Andes", mca="México y Centroamérica"),
    "pt": dict(src="CHELSA V2.1 · ClimaTec LATAM", area="da área", zones91="Zonas de vida de Holdridge, 1991–2020",
               zones61="Zonas de vida, 1961–1990 (método delta)", matrix="classe térmica × umidade",
               largest="Zonas mais extensas (% da área)", region="Região latitudinal", belt="Faixa altitudinal",
               thermal="Classe térmica", humidity="Província de umidade",
               change="Mudança 1961–1990 → 1991–2020", by_country="% da área que mudou de zona, por país",
               any="qualquer mudança", warmer="mais quente", colder="mais fria", drier="mais seca", wetter="mais úmida",
               unchanged="sem mudança", other="outra (região ↔ faixa)", trend_bt="Biotemperatura térmica",
               trend_p="Precipitação anual", per_dec="por década", ns="hachurado = não significativo (FDR q 0,10)",
               velocity="Velocidade climática |v| (km por década)", elev="elevação mediana (m)",
               shift="deslocamento (m por década)", lat="latitude (°)", dashed="1961–90 (tracejado) e 1991–2020",
               mc="Probabilidade de manter a zona (Monte Carlo, 100 realizações)",
               ent="Entropia entre produtos climáticos (bits)", window="último ano da janela de 30 anos",
               other_zone="área em outra zona que em 1961–1990 (%)", emergence="ano de emergência",
               not_emerged="cinza = sem emergência", comp_t="por classe térmica", comp_h="por província de umidade",
               andes="Andes", mca="México e América Central"),
    "en": dict(src="CHELSA V2.1 · ClimaTec LATAM", area="of the area", zones91="Holdridge life zones, 1991–2020",
               zones61="Life zones, 1961–1990 (delta method)", matrix="thermal class × humidity",
               largest="Largest zones (% of the area)", region="Latitudinal region", belt="Altitudinal belt",
               thermal="Thermal class", humidity="Humidity province",
               change="Change 1961–1990 → 1991–2020", by_country="% of the area that changed zone, by country",
               any="any change", warmer="warmer", colder="colder", drier="drier", wetter="wetter",
               unchanged="unchanged", other="other (region ↔ belt)", trend_bt="Thermal biotemperature",
               trend_p="Annual precipitation", per_dec="per decade", ns="hatched = not significant (FDR q 0.10)",
               velocity="Climate velocity |v| (km per decade)", elev="median elevation (m)",
               shift="shift (m per decade)", lat="latitude (°)", dashed="1961–90 (dashed) and 1991–2020",
               mc="Probability of keeping the zone (Monte Carlo, 100 realisations)",
               ent="Entropy across climate products (bits)", window="last year of the 30-year window",
               other_zone="area in another zone than 1961–1990 (%)", emergence="year of emergence",
               not_emerged="grey = not emerged", comp_t="by thermal class", comp_h="by humidity province",
               andes="Andes", mca="Mexico & Central America"),
}
CHANGE_KEYS = ["unchanged", "warmer", "colder", "drier", "wetter", "other"]


def num(v, lang, d=1):
    s = f"{v:,.{d}f}"
    return s if lang == "en" else s.replace(",", "X").replace(".", ",").replace("X", ".")


def name_of(code, lang):
    i = LEG["codes"].index(int(code))
    return LEG["names"][lang][i]


def save(fig, lang, name):
    d = ATLAS / lang
    d.mkdir(parents=True, exist_ok=True)
    fig.text(0.995, 0.005, TX[lang]["src"], ha="right", va="bottom", fontsize=7, color=F.TXT2)
    fig.savefig(d / f"{name}.png", dpi=150)
    plt.close(fig)
    print(f"  → atlas/{lang}/{name}.png", flush=True)


def caption(name, group, texts, wide=True):
    CAPTIONS[name] = {"grupo": group, "largo": wide, "legenda": texts}


def _bare(ax, ext):
    G._frame(ax, ext)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_xlabel("")
    ax.set_ylabel("")


def _matrix_legend(fig, rect, lang):
    ax = fig.add_axes(rect)
    Ts = np.arange(7, 0, -1)
    by_prov = {}
    for i, h in G._HOLDRIDGE_HEXAGONS.items():
        by_prov.setdefault(G.PROV_RATIO.get(h[3], -1), i)
    codes = np.array([[by_prov[c] * 100 + t * 10 for c in range(8)] for t in Ts])
    ax.imshow(G.zone_rgb(codes), aspect="auto")
    ax.set_xticks(range(8), LEG["provinces"][lang], rotation=70, fontsize=7)
    ax.set_yticks(range(7), [LEG["thermalNames"][lang][str(t)] for t in Ts], fontsize=7)
    ax.yaxis.tick_right()
    ax.set_title(TX[lang]["matrix"], fontsize=8, color=F.TXT2)


# ======================================================================================================
def fig_zonas():
    z, ext = G.zones(G.MAIN)
    comp = json.loads((ROOT / "dados" / "composicao_unidades.json").read_text())["LATAM"]["1991_2020"]
    top = comp[:12]
    for lang in LANGS:
        t = TX[lang]
        fig = plt.figure(figsize=(16, 9))
        ax = fig.add_axes([0.0, 0.03, 0.5, 0.9])
        ax.imshow(G.zone_rgb(z), extent=ext, interpolation="nearest")
        _bare(ax, ext)
        ax.set_title(t["zones91"], fontsize=13)
        _matrix_legend(fig, [0.62, 0.58, 0.12, 0.33], lang)
        bx = fig.add_axes([0.76, 0.06, 0.22, 0.4])
        y = np.arange(len(top))[::-1]
        cols = G.zone_rgb(np.array([c for c, _ in top]))
        bx.barh(y, [p for _, p in top], color=cols, edgecolor="#9a9a9a", lw=0.4)
        bx.set_yticks(y, [name_of(c, lang) for c, _ in top], fontsize=8)
        for yy, (_, p) in zip(y, top):
            bx.text(p + 0.3, yy, num(p, lang), va="center", fontsize=7.5, color=F.TXT2)
        bx.set_title(t["largest"], fontsize=10)
        bx.spines[["top", "right"]].set_visible(False)
        save(fig, lang, "fig_zonas")
    n = len(comp)
    c0, p0 = comp[0]
    caption("fig_zonas", "zonas", {lg: {
        "es": f"Zonas de vida de Holdridge (clasificación completa: zona, región latitudinal y piso altitudinal) de la "
              f"América Latina continental, normal 1991–2020 a 1 km. Colores: tono = provincia de humedad, "
              f"claridad = clase térmica. {n} zonas cubren ≥ 0,5% del área; la mayor es {name_of(c0, 'es')} "
              f"({num(p0, 'es')}%).",
        "pt": f"Zonas de vida de Holdridge (classificação completa: zona, região latitudinal e faixa altitudinal) da "
              f"América Latina continental, normal 1991–2020 a 1 km. Cores: matiz = província de umidade, "
              f"claridade = classe térmica. {n} zonas cobrem ≥ 0,5% da área; a maior é {name_of(c0, 'pt')} "
              f"({num(p0, 'pt')}%).",
        "en": f"Holdridge life zones (full classification: zone, latitudinal region and altitudinal belt) of "
              f"continental Latin America, 1991–2020 normal at 1 km. Colours: hue = humidity province, lightness = "
              f"thermal class. {n} zones cover ≥ 0.5% of the area; the largest is {name_of(c0, 'en')} "
              f"({num(p0, 'en')}%)."}[lg] for lg in LANGS})


def fig_ejes():
    z, ext = G.zones(G.MAIN)
    code = z.astype(int)
    reg, belt = code // 10 % 10, code % 10
    T, H = G.axes_of(code)
    reg_c = ["#191919", "#3b3b6b", "#0e3d7e", "#2370cd", "#6aabf1", "#f2c14e", "#d6452b"]
    belt_c = ["#e8e0c8", "#191919", "#5a3e8e", "#0e3d7e", "#2370cd", "#6aabf1", "#cce3fd"]
    th_c = ["#191919", "#5a3e8e", "#0e3d7e", "#2370cd", "#6aabf1", "#f2c14e", "#d6452b"]
    ok = code > 0
    w = np.cos(np.deg2rad(np.linspace(ext[3], ext[2], z.shape[0])))[:, None] * np.ones(z.shape)
    for lang in LANGS:
        t = TX[lang]
        fig, axs = plt.subplots(1, 4, figsize=(20, 6.6))
        spec = [(reg, range(1, 8), reg_c, lambda k: LEG["region"][lang][str(k)], t["region"], 1),
                (belt, [0, 6, 5, 4, 3, 2, 1], belt_c, lambda k: LEG["belt"][lang][str(k)], t["belt"], 0),
                (T, range(7, 0, -1), th_c, lambda k: LEG["thermalNames"][lang][str(k)], t["thermal"], 1),
                (H, range(8), [c for c in LEG["provinceColors"]], lambda k: LEG["provinces"][lang][k],
                 t["humidity"], 0)]
        for ax, (x, ks, cols, nm, title, off) in zip(axs, spec):
            cols = ["#" + c.lstrip("#") for c in cols]
            img = np.ma.masked_where(~ok | (x < 0), x - off)
            ax.imshow(img, extent=ext, cmap=ListedColormap(cols), vmin=-0.5, vmax=len(cols) - 0.5,
                      interpolation="nearest")
            _bare(ax, ext)
            ax.set_title(title, fontsize=12)
            tot = w[ok].sum()
            hs = []
            for k in ks:
                p = 100 * w[ok & (x == k)].sum() / tot
                if p > 0.05:
                    hs.append(Patch(color=cols[k - off], label=f"{nm(k)} ({num(p, lang)}%)"))
            ax.legend(handles=hs, loc="lower left", fontsize=7.5, frameon=False)
        fig.subplots_adjust(left=0.01, right=0.99, wspace=0.03, top=0.93, bottom=0.02)
        save(fig, lang, "fig_ejes")
    trop = 100 * w[ok & (reg == 7)].sum() / w[ok].sum()
    basal = 100 * w[ok & (belt == 0)].sum() / w[ok].sum()
    caption("fig_ejes", "zonas", {
        "es": f"Los tres ejes de la clasificación y la clase térmica en el sitio (región en el piso basal, si no el "
              f"piso). La región tropical cubre {num(trop, 'es')}% del área y el piso basal {num(basal, 'es')}%.",
        "pt": f"Os três eixos da classificação e a classe térmica no local (região na faixa basal, senão a "
              f"faixa). A região tropical cobre {num(trop, 'pt')}% da área e a faixa basal {num(basal, 'pt')}%.",
        "en": f"The three axes of the classification and the thermal class at the site (region in the basal belt, "
              f"otherwise the belt). The tropical region covers {num(trop, 'en')}% of the area and the basal belt "
              f"{num(basal, 'en')}%."})


def fig_cambio():
    (z0, ext), (z1, _) = G.zones(G.REF), G.zones(G.MAIN)
    c = G._change_class(z0, z1)
    d = pd.read_csv(ROOT / "dados" / "atlas_paises.csv")
    lat = d[d.GID_0 == "LATAM"].iloc[0]
    d = d[(d.GID_0 != "LATAM") & (d.area_km2 > 5000)].sort_values("changed_pct")
    cols = [col for _, col in G.CHANGE]
    for lang in LANGS:
        t = TX[lang]
        fig = plt.figure(figsize=(20, 8.6))
        a0 = fig.add_axes([0.0, 0.04, 0.3, 0.88])
        a0.imshow(G.zone_rgb(z0), extent=ext, interpolation="nearest")
        _bare(a0, ext)
        a0.set_title(t["zones61"], fontsize=11)
        a1 = fig.add_axes([0.31, 0.04, 0.3, 0.88])
        a1.imshow(c, extent=ext, cmap=ListedColormap(cols), vmin=-0.5, vmax=5.5, interpolation="nearest")
        _bare(a1, ext)
        a1.set_title(f"{t['change']}: {num(lat.changed_pct, lang)}% {t['area']}", fontsize=11)
        a1.legend(handles=[Patch(color=col, label=t[k]) for k, col in zip(CHANGE_KEYS, cols)], loc="lower left",
                  fontsize=8, frameon=False)
        bx = fig.add_axes([0.72, 0.07, 0.26, 0.85])
        y = np.arange(len(d))
        h = 0.36
        bx.barh(y + h / 2, d.warmer_pct, h, color=cols[1], label=t["warmer"])
        bx.barh(y + h / 2, d.colder_pct, h, left=d.warmer_pct, color=cols[2], label=t["colder"])
        bx.barh(y - h / 2, d.drier_pct, h, color=cols[3], label=t["drier"])
        bx.barh(y - h / 2, d.wetter_pct, h, left=d.drier_pct, color=cols[4], label=t["wetter"])
        bx.scatter(d.changed_pct, y, marker="|", s=160, color=F.TXT, zorder=3, label=t["any"])
        bx.set_yticks(y, d.COUNTRY, fontsize=8)
        bx.legend(loc="lower right", frameon=False, fontsize=8)
        bx.set_title(t["by_country"], fontsize=10)
        bx.spines[["top", "right"]].set_visible(False)
        save(fig, lang, "fig_cambio")
    top = d.sort_values("changed_pct", ascending=False).head(3)
    tops = {lg: ", ".join(f"{r.COUNTRY} {num(r.changed_pct, lg)}%" for r in top.itertuples()) for lg in LANGS}
    caption("fig_cambio", "cambio", {
        "es": f"Zonas de vida de la normal 1961–1990 (anomalía TerraClimate sumada a CHELSA) y tipo de cambio hasta "
              f"1991–2020 (primero la clase térmica, después la humedad). Cambió de zona el {num(lat.changed_pct, 'es')}% "
              f"del área: más cálida {num(lat.warmer_pct, 'es')}%, más seca {num(lat.drier_pct, 'es')}%, más húmeda "
              f"{num(lat.wetter_pct, 'es')}% (los ejes se superponen). Mayor cambio: {tops['es']}.",
        "pt": f"Zonas de vida da normal 1961–1990 (anomalia TerraClimate somada ao CHELSA) e tipo de mudança até "
              f"1991–2020 (primeiro a classe térmica, depois a umidade). Mudou de zona {num(lat.changed_pct, 'pt')}% da "
              f"área: mais quente {num(lat.warmer_pct, 'pt')}%, mais seca {num(lat.drier_pct, 'pt')}%, mais úmida "
              f"{num(lat.wetter_pct, 'pt')}% (os eixos se sobrepõem). Maior mudança: {tops['pt']}.",
        "en": f"Life zones of the 1961–1990 normal (TerraClimate anomaly added to CHELSA) and kind of change to "
              f"1991–2020 (thermal class first, then humidity). {num(lat.changed_pct, 'en')}% of the area changed "
              f"zone: warmer {num(lat.warmer_pct, 'en')}%, drier {num(lat.drier_pct, 'en')}%, wetter "
              f"{num(lat.wetter_pct, 'en')}% (the axes overlap). Largest change: {tops['en']}."})


def fig_composicion():
    comp = json.loads((ROOT / "dados" / "composicao_unidades.json").read_text())
    d = pd.read_csv(ROOT / "dados" / "atlas_paises.csv")
    d = d[(d.GID_0 != "LATAM") & (d.area_km2 > 5000)].sort_values("area_km2")
    rows_t, rows_h = [], []
    for g in d.GID_0:
        c = np.array([x[0] for x in comp[g]["1991_2020"]])
        p = np.array([x[1] for x in comp[g]["1991_2020"]])
        T, H = G.axes_of(c)
        rows_t.append([p[T == k].sum() for k in range(7, 0, -1)])
        rows_h.append([p[H == k].sum() for k in range(8)])
    rows_t, rows_h = np.array(rows_t), np.array(rows_h)
    th_c = ["#d6452b", "#f2c14e", "#6aabf1", "#2370cd", "#0e3d7e", "#5a3e8e", "#191919"]
    for lang in LANGS:
        t = TX[lang]
        fig, (a, b) = plt.subplots(1, 2, figsize=(17, 8.5), sharey=True)
        y = np.arange(len(d))
        for ax, M, cols, labs, title in (
                (a, rows_t, th_c, [LEG["thermalNames"][lang][str(k)] for k in range(7, 0, -1)], t["comp_t"]),
                (b, rows_h, ["#" + c for c in LEG["provinceColors"]], LEG["provinces"][lang], t["comp_h"])):
            left = np.zeros(len(d))
            for j in range(M.shape[1]):
                ax.barh(y, M[:, j], left=left, color=cols[j], label=labs[j], edgecolor="white", lw=0.3)
                left += M[:, j]
            ax.set_xlim(0, 100)
            ax.set_title(title, fontsize=11)
            ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.04), ncol=4, frameon=False, fontsize=7.5)
            ax.spines[["top", "right"]].set_visible(False)
        a.set_yticks(y, d.COUNTRY, fontsize=8.5)
        fig.subplots_adjust(left=0.1, right=0.98, top=0.95, bottom=0.14, wspace=0.05)
        save(fig, lang, "fig_composicion")
    caption("fig_composicion", "zonas", {
        "es": "Composición de cada país (1991–2020, % del área) por clase térmica y por provincia de humedad; "
              "países ordenados por área. Los detalles por unidad de primer nivel están en el mapa interactivo.",
        "pt": "Composição de cada país (1991–2020, % da área) por classe térmica e por província de umidade; "
              "países ordenados por área. O detalhe por unidade de primeiro nível está no mapa interativo.",
        "en": "Composition of each country (1991–2020, % of the area) by thermal class and by humidity province; "
              "countries sorted by area. The detail per first-level unit is in the interactive map."})


def fig_tendencias():
    name = "p09_trends_latam_1981_2024.tif"
    s = R.read_csv("p09_trends_summary_latam.csv")
    for lang in LANGS:
        t = TX[lang]
        fig, axs = plt.subplots(1, 2, figsize=(15, 8), layout="constrained")
        for ax, (j, title, unit, lim, cmap) in zip(axs, [
                (0, t["trend_bt"], f"°C {t['per_dec']}", 0.6, F.DIVERG.reversed()),
                (2, t["trend_p"], f"log₂ P {t['per_dec']}", 0.15, F.DIVERG)]):
            sl, ext = F.read_reduced(name, 3 * j + 1, 1)
            sig, _ = F.read_reduced(name, 3 * j + 3, 1)
            F._map(ax, sl, ext, cmap, TwoSlopeNorm(0, -lim, lim), label=unit)
            ns = np.ma.masked_where(sig.filled(1) > 0.5, np.ones(sig.shape))
            ax.contourf(np.linspace(ext[0], ext[1], sig.shape[1]), np.linspace(ext[3], ext[2], sig.shape[0]), ns,
                        levels=[0.5, 1.5], colors="none", hatches=["////"])
            ax.set_xticks([])
            ax.set_yticks([])
            ax.set_xlabel("")
            ax.set_ylabel("")
            ax.set_title(f"{title}: Sen 1981–2024\n{t['ns']}", fontsize=11)
        save(fig, lang, "fig_tendencias")
    print(s.head(12).to_string())
    caption("fig_tendencias", "cambio", {
        "es": "Tendencia de Sen por década 1981–2024 (TerraClimate, 0,1°; Mann-Kendall con corrección de Hamed-Rao y "
              "FDR de Benjamini-Hochberg q = 0,10) de la biotemperatura térmica y de log₂ de la precipitación anual.",
        "pt": "Tendência de Sen por década 1981–2024 (TerraClimate, 0,1°; Mann-Kendall com correção de Hamed-Rao e "
              "FDR de Benjamini-Hochberg q = 0,10) da biotemperatura térmica e de log₂ da precipitação anual.",
        "en": "Sen slope per decade 1981–2024 (TerraClimate, 0.1°; Mann-Kendall with the Hamed-Rao correction and "
              "Benjamini-Hochberg FDR q = 0.10) of the thermal biotemperature and of log₂ annual precipitation."})


def fig_velocidad():
    v, ext = F.read_reduced("p09c_velocity_latam.tif", 1, 1)
    d = R.read_csv("p09c_ascent_latam.csv")
    cols = {6: "#9dc8f7", 5: "#6aabf1", 4: "#2370cd", 3: "#0e3d7e", 2: "#5a3e8e", 1: "#191919"}
    for lang in LANGS:
        t = TX[lang]
        fig = plt.figure(figsize=(19, 8.5))
        a1 = fig.add_axes([0.0, 0.05, 0.3, 0.88])
        F._map(a1, np.ma.masked_invalid(np.abs(v.filled(np.nan))), ext, F.ORANGE, LogNorm(0.1, 100), label="km")
        a1.set_xticks([])
        a1.set_yticks([])
        a1.set_xlabel("")
        a1.set_ylabel("")
        a1.set_title(t["velocity"], fontsize=11)
        for k, (sy, lab, xl) in enumerate([("Andes", t["andes"], (-56, 12)),
                                           ("Mexico & Central America", t["mca"], (7, 33))]):
            ax = fig.add_axes([0.36 + 0.33 * k, 0.4, 0.29, 0.53])
            bx = fig.add_axes([0.36 + 0.33 * k, 0.07, 0.29, 0.25], sharex=ax)
            g = d[d.system == sy]
            for b, gb in g.groupby("belt"):
                gb = gb.set_index("lat_band").reindex(range(int(gb.lat_band.min()), int(gb.lat_band.max()) + 1))
                gb = gb.reset_index(names="lat_band")
                ax.plot(gb.lat_band + 0.5, gb.median_elev_1961, "--", color=cols[b], lw=1)
                ax.plot(gb.lat_band + 0.5, gb.median_elev_1991, "-", color=cols[b], lw=1.6,
                        label=LEG["belt"][lang][str(b)])
                bx.errorbar(gb.lat_band + 0.5 + (b - 3.5) * 0.08, gb.shift_m_per_decade,
                            yerr=[(gb.shift_m - gb.ci_low) / 3, (gb.ci_high - gb.shift_m) / 3], fmt="o", ms=2.5,
                            color=cols[b], elinewidth=0.6)
            ax.set_xlim(*xl)
            ax.set_ylabel(t["elev"])
            ax.set_title(f"{lab}: {t['dashed']}", fontsize=10)
            ax.legend(frameon=False, fontsize=7.5, ncol=3)
            ax.spines[["top", "right"]].set_visible(False)
            bx.axhline(0, color="#b5b5b5", lw=0.8)
            bx.set_ylim(-120, 160)
            bx.set_ylabel(t["shift"])
            bx.set_xlabel(t["lat"])
            bx.spines[["top", "right"]].set_visible(False)
        save(fig, lang, "fig_velocidad")
    caption("fig_velocidad", "cambio", {
        "es": "Velocidad climática de la biotemperatura térmica (tendencia 1981–2024 dividida por el gradiente "
              "espacial; Loarie et al., 2009) y elevación mediana de cada piso montano por banda de 1° de latitud en "
              "1961–1990 y 1991–2020, con el desplazamiento por década (intervalo bootstrap en bloques).",
        "pt": "Velocidade climática da biotemperatura térmica (tendência 1981–2024 dividida pelo gradiente "
              "espacial; Loarie et al., 2009) e elevação mediana de cada faixa montana por banda de 1° de latitude em "
              "1961–1990 e 1991–2020, com o deslocamento por década (intervalo bootstrap em blocos).",
        "en": "Climate velocity of the thermal biotemperature (1981–2024 trend divided by the spatial gradient; "
              "Loarie et al., 2009) and median elevation of each montane belt per 1° latitude band in 1961–1990 and "
              "1991–2020, with the shift per decade (block bootstrap interval)."})


def fig_incertidumbre():
    p, ext = F.read_reduced("v09_map_prob_latam.tif", 1, 1)
    e, ext2 = F.read_reduced("v04_zones_005deg.tif", 6, 1)
    pm = float(np.nanmean(p.filled(np.nan)))
    low = 100 * float(np.nanmean(p.filled(np.nan) < 0.5))
    for lang in LANGS:
        t = TX[lang]
        fig, axs = plt.subplots(1, 2, figsize=(15, 8), layout="constrained")
        F._map(axs[0], p, ext, F.BLUE, None, label="p", vmin=0, vmax=1)
        axs[0].set_title(t["mc"], fontsize=11)
        F._map(axs[1], e, ext2, F.ORANGE, None, label="bits", vmin=0, vmax=2)
        axs[1].set_title(t["ent"], fontsize=11)
        for ax in axs:
            ax.set_xticks([])
            ax.set_yticks([])
            ax.set_xlabel("")
            ax.set_ylabel("")
        save(fig, lang, "fig_incertidumbre")
    caption("fig_incertidumbre", "validacion", {
        "es": f"Incertidumbre: probabilidad de que el píxel conserve su zona cuando T y P se perturban con el error "
              f"de las estaciones (campos aleatorios con el variograma de los residuos; media {num(pm, 'es', 2)}; "
              f"{num(low, 'es')}% del área con p < 0,5) y entropía de la zona entre cinco productos climáticos "
              f"(CHELSA, TerraClimate, ERA5-Land, CHIRPS + CHELSA, WorldClim 1.4) a 0,05°.",
        "pt": f"Incerteza: probabilidade de o pixel manter a zona quando T e P são perturbados com o erro das "
              f"estações (campos aleatórios com o variograma dos resíduos; média {num(pm, 'pt', 2)}; "
              f"{num(low, 'pt')}% da área com p < 0,5) e entropia da zona entre cinco produtos climáticos "
              f"(CHELSA, TerraClimate, ERA5-Land, CHIRPS + CHELSA, WorldClim 1.4) a 0,05°.",
        "en": f"Uncertainty: probability that the pixel keeps its zone when T and P are perturbed with the station "
              f"error (random fields with the variogram of the residuals; mean {num(pm, 'en', 2)}; {num(low, 'en')}% "
              f"of the area with p < 0.5) and entropy of the zone across five climate products (CHELSA, "
              f"TerraClimate, ERA5-Land, CHIRPS + CHELSA, WorldClim 1.4) at 0.05°."})


def fig_normales():
    w = R.read_csv("p09f_windows_latam.csv")
    pt = R.read_csv("p09f_windows_points.csv")
    cols = dict(zip(CHANGE_KEYS, [c for _, c in G.CHANGE]))
    e = pt[pt.emergence.notna()]
    share = 100 * e.w.sum() / pt.w.sum()
    last = w.iloc[-1]
    for lang in LANGS:
        t = TX[lang]
        fig = plt.figure(figsize=(18, 7.5))
        a1 = fig.add_axes([0.05, 0.12, 0.5, 0.8])
        a1.fill_between(w.end_year, w.ci_low, w.ci_high, color="#cfcfcf")
        a1.plot(w.end_year, w.changed_vs_1961_1990_pct, color="#191919", lw=2, label=t["any"])
        for k in ("warmer", "drier", "wetter"):
            a1.plot(w.end_year, w[f"{k}_pct"], color=cols[k], lw=1.4, label=t[k])
        a1.axvline(1990, color="#b5b5b5", lw=0.8, ls="--")
        a1.axvline(1957.5, color="#b5b5b5", lw=0.8, ls=":")
        a1.text(1957.5, a1.get_ylim()[1] * 0.97, " CRU | TerraClimate", fontsize=8, color=F.TXT2, va="top")
        a1.set_xlabel(t["window"])
        a1.set_ylabel(t["other_zone"])
        a1.legend(frameon=False, fontsize=9, loc="upper center")
        a1.spines[["top", "right"]].set_visible(False)
        a3 = fig.add_axes([0.6, 0.08, 0.38, 0.84])
        a3.scatter(pt.lon, pt.lat, s=2, color="#e3e3e3")
        sc = a3.scatter(e.lon, e.lat, s=5, c=e.emergence, cmap=F.ORANGE.reversed(), vmin=1991, vmax=2024)
        F.borders("latam", a3)
        a3.set_aspect("equal")
        a3.set_xticks([])
        a3.set_yticks([])
        a3.set_xlabel("")
        a3.set_ylabel("")
        plt.colorbar(sc, ax=a3, shrink=0.7).set_label(t["emergence"])
        a3.set_title(f"{t['emergence']} ({t['not_emerged']})", fontsize=10)
        save(fig, lang, "fig_normales")
    caption("fig_normales", "cambio", {
        "es": f"Normales móviles de 30 años (CRU TS hasta 1957, TerraClimate después; 10 000 puntos): área en otra "
              f"zona que la de 1961–1990, con banda bootstrap del 95%. En la ventana 1995–2024 llega al "
              f"{num(last.changed_vs_1961_1990_pct, 'es')}%. Año de emergencia: cuando la zona sale de forma "
              f"duradera de la envolvente 1931–1990 ({num(share, 'es')}% del área hasta 2024).",
        "pt": f"Normais móveis de 30 anos (CRU TS até 1957, TerraClimate depois; 10 000 pontos): área em outra "
              f"zona que a de 1961–1990, com banda bootstrap de 95%. Na janela 1995–2024 chega a "
              f"{num(last.changed_vs_1961_1990_pct, 'pt')}%. Ano de emergência: quando a zona sai de forma "
              f"duradoura da envoltória 1931–1990 ({num(share, 'pt')}% da área até 2024).",
        "en": f"Moving 30-year normals (CRU TS until 1957, TerraClimate afterwards; 10 000 points): area in another "
              f"zone than the 1961–1990 one, with a 95% bootstrap band. The 1995–2024 window reaches "
              f"{num(last.changed_vs_1961_1990_pct, 'en')}%. Year of emergence: when the zone leaves the 1931–1990 "
              f"envelope for good ({num(share, 'en')}% of the area by 2024)."})


GROUPS = [("zonas", {"es": "Zonas de vida y ejes", "pt": "Zonas de vida e eixos", "en": "Life zones and axes"}),
          ("cambio", {"es": "Cambios observados", "pt": "Mudanças observadas", "en": "Observed changes"}),
          ("validacion", {"es": "Incertidumbre", "pt": "Incerteza", "en": "Uncertainty"})]
FIGURES = {"fig_zonas": fig_zonas, "fig_ejes": fig_ejes, "fig_composicion": fig_composicion,
           "fig_cambio": fig_cambio, "fig_tendencias": fig_tendencias, "fig_velocidad": fig_velocidad,
           "fig_normales": fig_normales, "fig_incertidumbre": fig_incertidumbre}


def write_json():
    f = ATLAS / "atlas.json"
    old = json.loads(f.read_text()) if f.exists() else {"grupos": []}
    prev = {x["arquivo"].removesuffix(".png"): x for g in old["grupos"] for x in g["figuras"]}
    grupos = []
    for gid, title in GROUPS:
        figs = []
        for name in FIGURES:
            c = CAPTIONS.get(name)
            if c is None and name in prev and prev[name].get("grupo") == gid:
                figs.append(prev[name])
            elif c is not None and c["grupo"] == gid:
                figs.append({"arquivo": f"{name}.png", "grupo": gid, "largo": c["largo"], "legenda": c["legenda"]})
        grupos.append({"id": gid, "titulo": title, "figuras": figs})
    f.write_text(json.dumps({"grupos": grupos}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"atlas/atlas.json: {sum(len(g['figuras']) for g in grupos)} figures")


if __name__ == "__main__":
    for n in sys.argv[1:] or FIGURES:
        print(n, flush=True)
        FIGURES[n]()
    write_json()
