# -*- coding: utf-8 -*-
"""Configuração comum do projeto holdridge_latam (zonas de vida de Holdridge da América Latina continental).

Mesma base da série ClimaTec (CL · AR · PY · BR): CHELSA V2.1 mensal, processamento em blocos,
GADM 4.1. Ver plan.md (decisões D1–D8) e memoria_projeto.md (estado atual).

Domínio (D1): México + América Central + América do Sul continental. Antilhas e ilhas oceânicas fora.
A prova de conceito roda primeiro na Costa Rica (DOMINIO = "CRI").
"""
import os
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
BRUTOS = RAIZ / "dados_brutos"                    # não versionado (.gitignore)
MENSAL_DIR = BRUTOS / "chelsa_mensal"
NORMAL_DIR = BRUTOS / "normais"
CLASSES_DIR = BRUTOS / "classificacoes"
GADM_DIR = BRUTOS / "gadm"
EXTERNOS_DIR = BRUTOS / "externos"
MAPAS_NAC_DIR = RAIZ / "mapas_nacionais"
LOGS_DIR = RAIZ / "logs"

# --- domínio --------------------------------------------------------------------------------------
# Países (ISO3) do domínio completo (D1): 21 unidades
PAISES_AMC = ["MEX", "GTM", "BLZ", "SLV", "HND", "NIC", "CRI", "PAN"]
PAISES_AMS = ["COL", "VEN", "GUY", "SUR", "GUF", "ECU", "PER", "BOL", "BRA", "PRY", "URY", "ARG", "CHL"]
PAISES = PAISES_AMC + PAISES_AMS

# bbox (oeste, sul, leste, norte) com margem de ~0,5°
BBOX = {
    "LATAM": (-118.0, -57.0, -34.0, 33.3),   # Baja California → Terra do Fogo; Ponta do Seixas
    "CRI": (-86.4, 7.5, -82.0, 11.7),        # Costa Rica continental (sem Isla del Coco)
}
DOMINIO = os.environ.get("HOLDRIDGE_DOMINIO", "CRI")   # "CRI" (prova de conceito) ou "LATAM"
OESTE, SUL, LESTE, NORTE = BBOX[DOMINIO]

# --- clima ----------------------------------------------------------------------------------------
VARIAVEIS = ["tas", "pr", "pet"]
PERIODOS = {"atual": (1991, 2020), "referencia": (1961, 1990)}
TENDENCIA = {"principal": (1981, 2024), "suplementar": (1951, 2024)}

BASE_URL = ("https://os.unil.cloud.switch.ch/chelsa02/chelsa/global/monthly/"
            "{var}/{ano}/CHELSA_{var}_{mes:02d}_{ano}_V.2.1.tif")

# --- Holdridge (3.0) ------------------------------------------------------------------------------
LAPSE_RATE = 6.0              # °C/km
LIMIAR_GEADA = 0.5            # dias/ano com Tmin < 0 °C (Lugo et al. 1999); sensibilidade 0,1 e 1
FUZZY = True

# --- áreas (D7) -----------------------------------------------------------------------------------
# Lambert Azimutal Igual-Área centrada no domínio; conferir distorção no México e na Patagônia
CRS_AREA = "+proj=laea +lat_0=-10 +lon_0=-80 +datum=WGS84 +units=m +no_defs"

IDIOMAS = ["es", "pt", "en"]
BLOCO = 400_000


def caminho_mensal(var, ano, mes):
    return MENSAL_DIR / DOMINIO.lower() / var / str(ano) / f"CHELSA_{var}_{mes:02d}_{ano}_{DOMINIO.lower()}.tif"


def caminho_normal(var, periodo="atual"):
    a, b = PERIODOS[periodo]
    return NORMAL_DIR / DOMINIO.lower() / f"chelsa_{DOMINIO.lower()}_{var}_normal_{a}_{b}.tif"
