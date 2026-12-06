# -*- coding: utf-8 -*-
"""Normais climatológicas do CHELSA V2.1 (tas, pr, pet) direto da fonte remota, sem baixar os mensais.

Para cada variável e mês: lê por /vsicurl/ só a janela do domínio (alinhada à grade nativa, sem
reamostragem) dos 30 anos, acumula a média por pixel (tolerante a anos faltantes) e grava uma normal
de 12 bandas (COG) que vai ao GitHub Release (release.py) e é apagada da máquina.

Retomável: pula variáveis já publicadas; dentro de uma variável, cada mês concluído fica num
checkpoint .npy em dados_brutos/_tmp/ (apagado após o upload).

Uso: HOLDRIDGE_DOMINIO=CRI python p02_normais.py [periodo]   (periodo = atual; 1961–90 virá pelo método delta)
A ETP (Penman-Monteith) não existe na fonte de mai/2019 a dez/2020: sua normal usa 28–29 anos.
"""
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import rasterio
import requests
from rasterio.windows import from_bounds

import config as C
import release as R

N_THREADS = 8
MAX_TENTATIVAS = 5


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
            d = bruto.astype("float32") * esc + desl
            if var == "tas":
                d -= 273.15
            if nd is not None:
                d[bruto == nd] = np.nan
            return d
        except Exception:  # noqa: BLE001
            try:
                if requests.head(url, timeout=30, allow_redirects=True).status_code == 404:
                    return None
            except requests.RequestException:
                pass
            time.sleep(3 * (t + 1))
    raise RuntimeError(f"falha ao ler {url}")


def normal_mes(var, mes, anos, jan):
    with ThreadPoolExecutor(N_THREADS) as ex:
        dados = list(ex.map(lambda a: ler(var, a, mes, jan), anos))
    usados = [a for a, d in zip(anos, dados) if d is not None]
    pilha = np.stack([d for d in dados if d is not None])
    with np.errstate(invalid="ignore"):
        media = np.nanmean(pilha, axis=0).astype("float32")
    return media, usados


def main(periodo="atual"):
    a0, a1 = C.PERIODOS[periodo]
    anos = list(range(a0, a1 + 1))
    jan, perfil = janela_e_perfil()
    print(f"Domínio {C.DOMINIO}: janela {perfil['width']}×{perfil['height']} px; {a0}–{a1}", flush=True)

    for var in C.VARIAVEIS:
        nome = C.nome_normal(var, periodo)
        if R.existe(nome):
            print(f"{nome}: já no release, pulando", flush=True)
            continue
        ckpt_dir = R.temporario(f"ckpt_{nome[:-4]}")
        ckpt_dir.mkdir(exist_ok=True)
        meta = {}
        for mes in range(1, 13):
            f = ckpt_dir / f"{mes:02d}.npy"
            fm = ckpt_dir / f"{mes:02d}.json"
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
