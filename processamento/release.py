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
GDAL_ENV = dict(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR", CPL_VSIL_CURL_ALLOWED_EXTENSIONS=".tif",
                GDAL_HTTP_MULTIRANGE="YES", GDAL_HTTP_MERGE_CONSECUTIVE_RANGES="YES",
                VSI_CACHE="TRUE", GDAL_CACHEMAX=256, GDAL_HTTP_MAX_RETRY="5", GDAL_HTTP_RETRY_DELAY="3")

# perfil COG para as saídas (leitura parcial por /vsicurl/)
PERFIL_COG = dict(driver="COG", compress="DEFLATE", predictor=2, blocksize=512, overviews="AUTO", BIGTIFF="IF_SAFER")


def url(nome, tag=TAG):
    return f"https://github.com/{REPO}/releases/download/{tag}/{nome}"


def vsi(nome, tag=TAG):
    """Caminho GDAL para ler o asset remoto (usa a cópia temporária se ainda não subiu)."""
    local = TMP_DIR / nome
    return str(local) if local.exists() else "/vsicurl/" + url(nome, tag)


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


def publicar(caminho, tag=TAG, apagar=True):
    """Sobe o arquivo ao Release (substitui se já existir) e apaga a cópia local."""
    caminho = Path(caminho)
    garantir_release(tag)
    _gh("release", "upload", tag, str(caminho), "--clobber")
    ativos.cache_clear()
    if apagar:
        caminho.unlink()
    print(f"  ↑ release {tag}: {caminho.name}", flush=True)


def limpar_tmp():
    shutil.rmtree(TMP_DIR, ignore_errors=True)
