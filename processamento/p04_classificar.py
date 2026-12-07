# -*- coding: utf-8 -*-
"""Zonas de vida de Holdridge (classificação completa) na normal CHELSA.

Entradas (Release, lidas por /vsicurl/): normais tas/pr (p02), dem_<dom>.tif, limites_<dom>.tif.
ETP de Holdridge (58,93 × BT; ETP Penman-Monteith fica para a sensibilidade, V8). Geada: por ora a linha
crítica de temperatura (geada=None); a máscara de dias de geada (p04b) entra quando existir.
Hexágono pelo método "faixas" (D9); região/faixa pela BT térmica (D10, D11); agrometeorologiapy ≥ 1.4.0.

Processa em faixas de linhas (FAIXA_LINHAS) para caber em 8 GiB. O mapa de zonas (pequeno) é montado em GTiff
temporário e convertido para COG; as variáveis (float32, grandes) saem uma faixa por vez (COG que sobe e é apagado
na hora) e um .vrt no Release junta as faixas: o pico em disco fica em ~1 GB em vez de ~8 GB.

Saídas:
  Release: holdridge_<dom>_<a0>_<a1>.tif  bandas uint16: zona (código id38*100+região*10+faixa, bruto),
           zona_moda3x3 (mapas), id38, regiao, faixa
           holdridge_vars_<dom>_<a0>_<a1>.vrt  mosaic of holdridge_vars_<dom>_<a0>_<a1>_rNNNNN.tif (one COG per
           row stripe, NNNNN = first row) float32 (K.HD_FLOAT): biotemperatura, BT térmica, BT0, P_anual, ETP_anual, razao_ETP,
           BT0 corrigida, BT efetiva
           (runs before 07/12/2026 have a single holdridge_vars_<dom>_<a0>_<a1>.tif; see release.mosaico_ou_tif)
  Git:     dados/legenda_zonas_<dom>.csv e dados/composicao_<dom>_<a0>_<a1>.csv (área por unidade × zona)
"""
import os
import sys
import time

import agrometeorologiapy as amp
import numpy as np
import pandas as pd
import rasterio
from rasterio.shutil import copy as rio_copy
from rasterio.windows import Window

import classif as K
import config as C
import release as R
from p02_normais import ler_normal_mes

DOM = C.DOMINIO.lower()
FAIXA_LINHAS = 1200


def _ler(nome, banda, jan):
    with rasterio.Env(**R.GDAL_ENV), rasterio.open(R.vsi(nome)) as s:
        return s.read(banda, window=jan), s.profile


def _para_cog(gtiff, nome, categorico=False):
    destino = R.temporario(nome)
    opts = {k: v for k, v in (R.PERFIL_COG_CAT if categorico else R.PERFIL_COG).items() if k != "driver"}
    with rasterio.open(gtiff) as s:
        opts["predictor"] = 3 if s.dtypes[0] == "float32" else 2
    rio_copy(gtiff, destino, driver="COG", **opts)
    gtiff.unlink()
    R.publicar(destino)


def _vars_stripe_name(saida_vars, r0):
    return saida_vars.replace(".vrt", f"_r{r0:05d}.tif")


def _write_vars_vrt(path, saida_vars, stripes, W, H, perfil, descriptions):
    """VRT mosaic of the stripe COGs. Sources are relative to the VRT, so it works from the Release URL
    (/vsicurl/) and survives a change of tag; GDAL uses the stripes' own overviews for reduced reads."""
    from xml.sax.saxutils import escape
    gt = ",".join(repr(float(v)) for v in perfil["transform"].to_gdal())   # full precision (== the .tif grid)
    out = [f'<VRTDataset rasterXSize="{W}" rasterYSize="{H}">',
           f"  <SRS>{escape(perfil['crs'].to_wkt())}</SRS>", f"  <GeoTransform>{gt}</GeoTransform>"]
    for b, desc in enumerate(descriptions, 1):
        out += [f'  <VRTRasterBand dataType="Float32" band="{b}">', f"    <Description>{desc}</Description>",
                "    <NoDataValue>nan</NoDataValue>"]
        for r0, h in stripes:
            out += ["    <SimpleSource>",
                    f'      <SourceFilename relativeToVRT="1">{_vars_stripe_name(saida_vars, r0)}</SourceFilename>',
                    f"      <SourceBand>{b}</SourceBand>",
                    f'      <SourceProperties RasterXSize="{W}" RasterYSize="{h}" DataType="Float32" '
                    'BlockXSize="512" BlockYSize="512"/>',
                    f'      <SrcRect xOff="0" yOff="0" xSize="{W}" ySize="{h}"/>',
                    f'      <DstRect xOff="0" yOff="{r0}" xSize="{W}" ySize="{h}"/>',
                    "    </SimpleSource>"]
        out.append("  </VRTRasterBand>")
    out.append("</VRTDataset>")
    path.write_text("\n".join(out) + "\n")


FROST_NAME = "frost_days_latam_1991_2020.tif"     # p04b; the LatAm map also serves the CRI (same CHELSA grid)


def _frost(jan, tr):
    """Frost (bool) for a window of the domain grid: mean frost days/yr >= C.LIMIAR_GEADA (Lugo et al. 1999).
    None if the frost map does not exist yet (the library then uses the critical temperature line)."""
    if not R.existe(FROST_NAME):
        return None
    from rasterio.windows import bounds, from_bounds
    with rasterio.Env(**R.GDAL_ENV), rasterio.open(R.vsi(FROST_NAME)) as s:
        w = from_bounds(*bounds(jan, tr), transform=s.transform).round_offsets().round_lengths()
        d = s.read(1, window=w, boundless=True, fill_value=s.nodata, out_shape=(int(jan.height), int(jan.width)))
        esc, nd = float(s.tags()["escala"]), s.nodata
    return (d != nd) & (d * esc >= C.LIMIAR_GEADA)


def main(periodo="atual"):
    a0, a1 = C.PERIODOS[periodo]
    saida = f"holdridge_{DOM}_{a0}_{a1}.tif"
    saida_vars = f"holdridge_vars_{DOM}_{a0}_{a1}.vrt"
    if R.existe(saida) and R.existe(saida_vars):
        print(f"{saida}: já no release, pulando")
        return
    usa_geada = R.existe(FROST_NAME)
    if not usa_geada and C.DOMINIO == "LATAM" and os.environ.get("HOLDRIDGE_SEM_GEADA") != "1":
        sys.exit(f"{FROST_NAME} not in the Release yet (run p04b_frost.py); HOLDRIDGE_SEM_GEADA=1 to run without it")
    print(f"frost: {'map ' + FROST_NAME if usa_geada else 'critical temperature line (16.97 C)'}; "
          f"region by {C.REGIAO_POR}; library {amp.__version__}", flush=True)

    with rasterio.Env(**R.GDAL_ENV), rasterio.open(R.vsi(f"dem_{DOM}.tif")) as s:
        perfil = s.profile
    H, W, tr = perfil["height"], perfil["width"], perfil["transform"]
    base = dict(driver="GTiff", width=W, height=H, crs=perfil["crs"], transform=tr, tiled=True,
                blockxsize=512, blockysize=512, compress="deflate", BIGTIFF="IF_SAFER")
    tmp_int = R.temporario(saida.replace(".tif", "_tmp.tif"))
    stripes = []                                  # (first row, rows) of the vars stripes written
    nomes, comp = {}, []
    zona_total = np.zeros((H, W), "uint16")       # para o filtro de moda no domínio inteiro (2 B/pixel)
    area_lin = K.area_km2(tr, (H, 1))[:, 0]
    bandas_int = ["zona", "zona_moda3x3", "id38", "regiao", "faixa"]

    with rasterio.open(tmp_int, "w", **base, count=5, dtype="uint16", nodata=0, predictor=2) as di:
        for i, k in enumerate(bandas_int, 1):
            di.set_band_description(i, k)
        for r0 in range(0, H, FAIXA_LINHAS):
            t = time.time()
            h = min(FAIXA_LINHAS, H - r0)
            jan = Window(0, r0, W, h)
            adm1, _ = _ler(f"limites_{DOM}.tif", 2, jan)
            terra = adm1 > 0
            if not terra.any():
                continue
            elev, _ = _ler(f"dem_{DOM}.tif", 1, jan)
            T = np.stack([ler_normal_mes("tas", m, periodo, jan)[terra] for m in range(1, 13)])
            P = np.stack([ler_normal_mes("pr", m, periodo, jan)[terra] for m in range(1, 13)])
            ok = np.all(np.isfinite(T), 0) & np.all(np.isfinite(P), 0) & np.isfinite(elev[terra])
            idx = np.flatnonzero(terra)[ok]
            lat = np.broadcast_to(K.latitudes(tr, (H, 1))[r0:r0 + h], (h, W)).ravel()[idx]
            g = _frost(jan, tr)
            g = None if g is None else g.ravel()[idx]
            r, nm = K.holdridge(T[:, ok], P[:, ok], lat, elev.ravel()[idx], geada=g)
            nomes.update(nm)
            del T, P

            def grade(v, dtype, fill):
                g = np.full(h * W, fill, dtype)
                g[idx] = v
                return g.reshape(h, W)

            zona = grade(r["zona"], "uint16", 0)
            zona_total[r0:r0 + h] = zona
            di.write(zona, 1, window=jan)
            di.write(grade(r["id"], "uint16", 0), 3, window=jan)
            di.write(grade(r["regiao"], "uint16", 0), 4, window=jan)
            di.write(grade(r["faixa"], "uint16", 0), 5, window=jan)
            # vars: this stripe as its own COG, uploaded and deleted right away (keeps the disk peak small)
            nome_faixa = _vars_stripe_name(saida_vars, r0)
            tmp_faixa = R.temporario(nome_faixa.replace(".tif", "_tmp.tif"))
            perfil_faixa = {**base, "height": h, "transform": rasterio.windows.transform(jan, tr)}
            with rasterio.open(tmp_faixa, "w", **perfil_faixa, count=len(K.HD_FLOAT), dtype="float32",
                               nodata=np.nan, predictor=3) as dv:
                for i, k in enumerate(K.HD_FLOAT, 1):
                    dv.set_band_description(i, k)
                    dv.write(grade(r[k], "float32", np.nan), i)
            _para_cog(tmp_faixa, nome_faixa)
            stripes.append((r0, h))
            lin = idx // W
            comp.append(pd.DataFrame({"id_adm1": adm1.ravel()[idx], "codigo": r["zona"],
                                      "area_km2": area_lin[r0 + lin]})
                        .groupby(["id_adm1", "codigo"], as_index=False).area_km2.sum())
            print(f"  linhas {r0}–{r0 + h}: {len(idx):,} px, {time.time() - t:.0f} s", flush=True)

        print("filtro de moda 3×3...", flush=True)
        # moda por faixas com 1 linha de sobreposição (mesmo resultado que no domínio inteiro)
        for r0 in range(0, H, FAIXA_LINHAS):
            h = min(FAIXA_LINHAS, H - r0)
            a, b = max(0, r0 - 1), min(H, r0 + h + 1)
            bloco = zona_total[a:b]
            if not bloco.any():
                continue
            moda = np.where(bloco > 0, K.filtro_moda(bloco), 0).astype("uint16")
            di.write(moda[r0 - a:r0 - a + h], 2, window=Window(0, r0, W, h))
        di.update_tags(periodo=f"{a0}-{a1}", etp="Holdridge 58.93*BT",
                       geada=(f"{FROST_NAME} >= {C.LIMIAR_GEADA} d/yr" if usa_geada else "linha critica (16.97 C)"),
                       regiao_por=C.REGIAO_POR,
                       fuzzy=str(C.FUZZY), metodo_hexagono=C.METODO_HEXAGONO, biblioteca=amp.__version__,
                       lapse_rate=str(C.LAPSE_RATE), codigo="id38*100+regiao*10+faixa")
    del zona_total

    _para_cog(tmp_int, saida, categorico=True)
    vrt = R.temporario(saida_vars)
    _write_vars_vrt(vrt, saida_vars, stripes, W, H, perfil, K.HD_FLOAT)
    R.publicar(vrt)

    leg = pd.DataFrame([(c, c // 100, (c // 10) % 10, c % 10, pt, en) for c, (pt, en) in sorted(nomes.items())],
                       columns=["codigo", "id38", "regiao", "faixa", "classe_pt", "classe_en"])
    leg.to_csv(C.RAIZ / "dados" / f"legenda_zonas_{DOM}.csv", index=False)
    unid = pd.read_csv(C.RAIZ / "dados" / f"unidades_{DOM}.csv")
    comp = pd.concat(comp).groupby(["id_adm1", "codigo"], as_index=False).area_km2.sum()
    comp["pct"] = 100 * comp.area_km2 / comp.groupby("id_adm1").area_km2.transform("sum")
    comp = comp.merge(unid[["id_adm1", "GID_0", "GID_1", "NAME_1"]], on="id_adm1").merge(
        leg[["codigo", "classe_pt", "classe_en"]], on="codigo")
    comp.to_csv(C.RAIZ / "dados" / f"composicao_{DOM}_{a0}_{a1}.csv", index=False, float_format="%.3f")

    tot = comp.groupby("codigo").area_km2.sum().sort_values(ascending=False)
    print(f"{len(tot)} zonas completas ({leg.id38.nunique()} id38); área total {tot.sum():,.0f} km²")
    for c, a in tot.head(40).items():
        print(f"  {c:5d} {nomes[c][0]:<55s} {a:11,.0f} km² {100 * a / tot.sum():5.1f}%")


if __name__ == "__main__":
    main(*sys.argv[1:])
