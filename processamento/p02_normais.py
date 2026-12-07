# -*- coding: utf-8 -*-
"""Normais climatológicas do CHELSA V2.1 (tas, pr, pet) direto da fonte remota, sem baixar os mensais.

Para cada variável e mês: lê por /vsicurl/ só a janela do domínio (alinhada à grade nativa, sem
reamostragem) dos 30 anos, acumulando soma e contagem por pixel (tolerante a anos faltantes; no máximo
N_THREADS leituras em memória), e publica a média no GitHub Release (release.py).

Formato no Release:
  CRI  : um COG float32 de 12 bandas por variável (chelsa_cri_<var>_normal_<a0>_<a1>.tif)
  LATAM: um COG por variável e mês, inteiro escalado (…_m01.tif … _m12.tif), para caber no limite de 2 GiB:
         tas int16 × 0,01 °C; pr e pet uint16 × 0,1 mm (escala/nodata nas tags). Use ler_normal_mes().
Retomável: no LATAM cada mês publicado é o checkpoint (pula o que já está no Release); no CRI há
checkpoint .npy por mês em dados_brutos/_tmp/.

Uso: HOLDRIDGE_DOMINIO=LATAM python p02_normais.py [periodo]
A ETP (Penman-Monteith) não existe na fonte de mai/2019 a dez/2020: sua normal usa 28–29 anos.
"""
import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import rasterio
import requests
from rasterio.windows import from_bounds

import config as C
import release as R

POR_MES = C.DOMINIO != "CRI"
N_THREADS = int(os.environ.get("HOLDRIDGE_THREADS", 3 if POR_MES else 8))
MAX_TENTATIVAS = 6
ESCALA = {"tas": ("int16", 0.01, -32768), "pr": ("uint16", 0.1, 65535), "pet": ("uint16", 0.1, 65535),
          "tasmin": ("int16", 0.01, -32768)}


def nome_normal_mes(var, mes, periodo="atual"):
    return C.nome_normal(var, periodo).replace(".tif", f"_m{mes:02d}.tif")


def ler_normal_mes(var, mes, periodo="atual", janela=None):
    """Normal de um mês em unidades físicas (float32, NaN = sem dado), de qualquer dos dois formatos."""
    with rasterio.Env(**R.GDAL_ENV):
        if POR_MES:
            with rasterio.open(R.vsi(nome_normal_mes(var, mes, periodo))) as s:
                bruto = s.read(1, window=janela)
                esc, nd = float(s.tags()["escala"]), s.nodata
            d = bruto.astype("float32") * esc
            d[bruto == nd] = np.nan
            return d
        with rasterio.open(R.vsi(C.nome_normal(var, periodo))) as s:
            return s.read(mes, window=janela)


def janela_e_perfil():
    """Janela do bbox na grade nativa do CHELSA (a mesma para todos os arquivos) e perfil de saída."""
    url = C.BASE_URL.format(var="tas", ano=2000, mes=1)
    with rasterio.Env(**R.GDAL_ENV), rasterio.open("/vsicurl/" + url) as src:
        jan = from_bounds(C.OESTE, C.SUL, C.LESTE, C.NORTE, transform=src.transform)
        jan = jan.round_offsets().round_lengths()
        transform = src.window_transform(jan)
    perfil = dict(width=int(jan.width), height=int(jan.height), count=12, dtype="float32",
                  crs="EPSG:4326", transform=transform, nodata=np.nan, **R.PERFIL_COG)
    perfil["predictor"] = 3
    return jan, perfil


def ler(var, ano, mes, jan):
    """Recorte em unidades físicas (tas °C; pr, pet mm/mês); None se o mês não existe na fonte."""
    url = C.BASE_URL.format(var=var, ano=ano, mes=mes)
    for t in range(MAX_TENTATIVAS):
        try:
            with rasterio.Env(**R.GDAL_ENV), rasterio.open("/vsicurl/" + url) as src:
                bruto = src.read(1, window=jan)
                esc, desl, nd = src.scales[0], src.offsets[0], src.nodata
            d = bruto.astype("float32")
            d *= esc
            d += desl - (273.15 if var.startswith("tas") else 0.0)
            if nd is not None:
                d[bruto == nd] = np.nan
            return d
        except Exception:  # noqa: BLE001
            try:
                if requests.head(url, timeout=30, allow_redirects=True).status_code == 404:
                    return None
            except requests.RequestException:
                pass
            time.sleep(5 * (t + 1))
    raise RuntimeError(f"falha ao ler {url}")


def normal_mes(var, mes, anos, jan):
    """Média por pixel acumulada aos poucos (no máximo N_THREADS recortes em memória)."""
    soma = cont = None
    usados = []
    with ThreadPoolExecutor(N_THREADS) as ex:
        for i in range(0, len(anos), N_THREADS):
            lote = anos[i:i + N_THREADS]
            for ano, d in zip(lote, ex.map(lambda a: ler(var, a, mes, jan), lote)):
                if d is None:
                    continue
                if soma is None:
                    soma = np.zeros(d.shape, "float32")
                    cont = np.zeros(d.shape, "uint8")
                ok = np.isfinite(d)
                soma[ok] += d[ok]
                cont += ok
                usados.append(ano)
                del d, ok
    with np.errstate(invalid="ignore", divide="ignore"):
        soma /= cont
    soma[cont == 0] = np.nan
    return soma, usados


def publicar_mes(var, mes, media, usados, perfil, periodo, a0, a1):
    dtype, esc, nd = ESCALA[var]
    q = np.round(media / esc)
    q[~np.isfinite(media)] = nd
    nome = nome_normal_mes(var, mes, periodo)
    destino = R.temporario(nome)
    p = {k: perfil[k] for k in ("width", "height", "crs", "transform")}
    with rasterio.open(destino, "w", **p, count=1, dtype=dtype, nodata=nd,
                       **{**R.PERFIL_COG, "predictor": 2}) as dst:
        dst.write(q.astype(dtype), 1)
        dst.set_band_description(1, f"{var}_{mes:02d}")
        dst.update_tags(variavel=var, mes=mes, periodo=f"{a0}-{a1}", fonte="CHELSA V2.1 mensal", escala=esc,
                        unidade="degC" if var.startswith("tas") else "mm/mes", anos=json.dumps(usados))
    del q
    R.publicar(destino)


def main(periodo="atual"):
    a0, a1 = C.PERIODOS[periodo]
    anos = list(range(a0, a1 + 1))
    jan, perfil = janela_e_perfil()
    print(f"Domínio {C.DOMINIO}: janela {perfil['width']}×{perfil['height']} px; {a0}–{a1}; "
          f"{N_THREADS} leituras simultâneas", flush=True)

    for var in C.VARIAVEIS:
        if POR_MES:
            for mes in range(1, 13):
                if R.existe(nome_normal_mes(var, mes, periodo)):
                    continue
                t = time.time()
                media, usados = normal_mes(var, mes, anos, jan)
                publicar_mes(var, mes, media, usados, perfil, periodo, a0, a1)
                del media
                print(f"  {var} {mes:02d}: {len(usados)} anos, {(time.time() - t) / 60:.1f} min", flush=True)
            continue

        nome = C.nome_normal(var, periodo)
        if R.existe(nome):
            print(f"{nome}: já no release, pulando", flush=True)
            continue
        ckpt_dir = R.temporario(f"ckpt_{nome[:-4]}")
        ckpt_dir.mkdir(exist_ok=True)
        meta = {}
        for mes in range(1, 13):
            f, fm = ckpt_dir / f"{mes:02d}.npy", ckpt_dir / f"{mes:02d}.json"
            if f.exists() and fm.exists():
                meta[mes] = json.loads(fm.read_text())
                continue
            t = time.time()
            media, usados = normal_mes(var, mes, anos, jan)
            np.save(f, media)
            fm.write_text(json.dumps(usados))
            meta[mes] = usados
            print(f"  {var} {mes:02d}: {len(usados)} anos, {time.time() - t:.0f} s", flush=True)
        destino = R.temporario(nome)
        with rasterio.open(destino, "w", **perfil) as dst:
            for mes in range(1, 13):
                dst.write(np.load(ckpt_dir / f"{mes:02d}.npy"), mes)
                dst.set_band_description(mes, f"{var}_{mes:02d}")
            dst.update_tags(variavel=var, periodo=f"{a0}-{a1}", fonte="CHELSA V2.1 mensal",
                            unidade="degC" if var == "tas" else "mm/mes",
                            anos_por_mes=json.dumps({m: len(u) for m, u in meta.items()}))
        R.publicar(destino)
        for p in ckpt_dir.iterdir():
            p.unlink()
        ckpt_dir.rmdir()


if __name__ == "__main__":
    main(*sys.argv[1:])
