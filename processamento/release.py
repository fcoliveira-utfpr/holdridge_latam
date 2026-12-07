# -*- coding: utf-8 -*-
"""Arquivos pesados no GitHub Releases, lidos direto pela URL (sem cópia local).

Fluxo de cada saída pesada:
    caminho = release.temporario("zonas_cri_1991_2020.tif")   # grava aqui (COG)
    ... escreve ...
    release.publicar(caminho)                                 # sobe ao Release e apaga o local
Leitura:
    with rasterio.open(release.vsi("zonas_cri_1991_2020.tif")) as src: ...
Retomada:
    if release.existe("zonas_cri_1991_2020.tif"): pular

O repositório precisa ser público para o /vsicurl/ funcionar sem token.
Limite do GitHub: 2 GiB por asset (dividir por bloco/país se passar).
"""
import functools
import json
import shutil
import subprocess
from pathlib import Path

import config as C

REPO = "fcoliveira-utfpr/holdridge_latam"
TAG = "dados-v0.1"                       # trocar a cada versão de dados (dados-v1.0 = DOI/Zenodo)
TMP_DIR = C.RAIZ / "dados_brutos" / "_tmp"   # só trânsito; esvaziado após cada upload

# opções GDAL para leitura remota eficiente
GDAL_ENV = dict(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR", CPL_VSIL_CURL_ALLOWED_EXTENSIONS=".tif,.vrt",
                GDAL_HTTP_MULTIRANGE="YES", GDAL_HTTP_MERGE_CONSECUTIVE_RANGES="YES",
                VSI_CACHE="TRUE", GDAL_CACHEMAX=256, GDAL_HTTP_MAX_RETRY="5", GDAL_HTTP_RETRY_DELAY="3")

# perfil COG para as saídas (leitura parcial por /vsicurl/). Overviews: média para variáveis contínuas;
# para mapas de categorias (limites, zonas) use PERFIL_COG_CAT (moda): interpolar inventa códigos.
PERFIL_COG = dict(driver="COG", compress="DEFLATE", predictor=2, blocksize=512, overviews="AUTO",
                  resampling="AVERAGE", BIGTIFF="IF_SAFER")
PERFIL_COG_CAT = {**PERFIL_COG, "resampling": "MODE"}


def url(nome, tag=TAG):
    return f"https://github.com/{REPO}/releases/download/{tag}/{nome}"


def vsi(nome, tag=TAG):
    """Caminho GDAL para ler o asset remoto (usa a cópia temporária se ainda não subiu)."""
    local = TMP_DIR / nome
    return str(local) if local.exists() else "/vsicurl/" + url(nome, tag)


def mosaico_ou_tif(nome_tif, tag=TAG):
    """Striped outputs (p04 vars) are published as row-stripe COGs plus a .vrt mosaic; older runs as one .tif.
    Returns the .vrt name if it is in the Release, otherwise the .tif name."""
    vrt = nome_tif.replace(".tif", ".vrt")
    return vrt if existe(vrt, tag) else nome_tif


def temporario(nome):
    TMP_DIR.mkdir(parents=True, exist_ok=True)
    return TMP_DIR / nome


def _gh(*args):
    return subprocess.run(["gh", *args, "-R", REPO], check=True, capture_output=True, text=True).stdout


def garantir_release(tag=TAG, titulo=None):
    try:
        _gh("release", "view", tag)
    except subprocess.CalledProcessError:
        _gh("release", "create", tag, "--title", titulo or f"Dados {tag}",
            "--notes", "Arquivos pesados do holdridge_latam (COG). Ler por /vsicurl/ ou baixar.")
    ativos.cache_clear()


@functools.lru_cache(maxsize=None)
def ativos(tag=TAG):
    """Nomes dos assets já publicados (cacheado; limpo a cada publicação)."""
    try:
        out = _gh("release", "view", tag, "--json", "assets")
    except subprocess.CalledProcessError:
        return frozenset()
    return frozenset(a["name"] for a in json.loads(out)["assets"])


def existe(nome, tag=TAG):
    return nome in ativos(tag)


def _md5(caminho):
    import hashlib
    h = hashlib.md5()
    with open(caminho, "rb") as f:
        for parte in iter(lambda: f.read(1 << 22), b""):
            h.update(parte)
    return h.hexdigest()


def _esperar_cdn(nome, md5_local, tag=TAG, max_min=20):
    """Depois de substituir um asset de mesmo nome, o link público (CDN) pode servir a versão antiga por
    alguns minutos. Espera até o download bater com o arquivo local."""
    import hashlib
    import time
    import requests
    for t in range(max_min * 2):
        h = hashlib.md5()
        with requests.get(url(nome, tag), stream=True, timeout=120) as r:
            for parte in r.iter_content(1 << 22):
                h.update(parte)
        if h.hexdigest() == md5_local:
            return
        time.sleep(30)
    raise RuntimeError(f"CDN ainda serve versão antiga de {nome} após {max_min} min")


def publicar(caminho, tag=TAG, apagar=True):
    """Sobe o arquivo ao Release (substitui se já existir) e apaga a cópia local. Na substituição, espera o
    link público servir a versão nova antes de apagar (evita ler a versão antiga logo depois)."""
    caminho = Path(caminho)
    garantir_release(tag)
    substitui = existe(caminho.name, tag)
    _gh("release", "upload", tag, str(caminho), "--clobber")
    ativos.cache_clear()
    # always check: a name may have been used before by an asset that was renamed or deleted (CDN cache)
    _esperar_cdn(caminho.name, _md5(caminho), tag)
    if apagar:
        caminho.unlink()
    print(f"  ↑ release {tag}: {caminho.name}" + (" (substituído; CDN conferida)" if substitui else ""), flush=True)


def limpar_tmp():
    shutil.rmtree(TMP_DIR, ignore_errors=True)
