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
BRUTOS = RAIZ / "dados_brutos"                    # só trânsito (_tmp); dados pesados ficam no Release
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

# Ilhas oceânicas excluídas (D1): partes de polígono a mais de DIST_ILHA_KM do continente saem da máscara;
# as caixas abaixo garantem as conhecidas mesmo se a regra de distância mudar
DIST_ILHA_KM = 100
# unidades de 1º nível inteiras fora (ilhas do Caribe; Antilhas fora por D1)
ADM1_EXCLUIR = ["San Andrés y Providencia", "Dependencias Federales"]
ILHAS_EXCLUIR = {
    "Isla Guadalupe (MX)": (-118.5, 28.7, -118.0, 29.3),
    "Revillagigedo (MX)": (-115.0, 18.0, -110.5, 19.6),
    "Clipperton/Alijos (MX)": (-115.9, 24.8, -115.6, 25.1),
    "Isla del Coco (CR)": (-87.2, 5.4, -86.9, 5.7),
    "Malpelo (CO)": (-81.7, 3.9, -81.5, 4.1),
    "San Andrés e Providencia (CO)": (-82.0, 12.0, -78.0, 16.5),
    "Galápagos (EC)": (-92.5, -1.6, -89.0, 1.8),
    "Juan Fernández (CL)": (-81.0, -34.0, -78.6, -33.4),
    "Desventuradas (CL)": (-80.3, -26.5, -79.8, -26.2),
    "Islas del Cisne (HN)": (-84.0, 17.3, -83.8, 17.5),
}

# --- clima ----------------------------------------------------------------------------------------
VARIAVEIS = ["tas", "pr", "pet", "tasmin"]   # tasmin: frost line (p04b)
PERIODOS = {"atual": (1991, 2020), "referencia": (1961, 1990)}
TENDENCIA = {"principal": (1981, 2024), "suplementar": (1951, 2024)}

BASE_URL = ("https://os.unil.cloud.switch.ch/chelsa02/chelsa/global/monthly/"
            "{var}/{ano}/CHELSA_{var}_{mes:02d}_{ano}_V.2.1.tif")

# --- Holdridge (3.0) ------------------------------------------------------------------------------
LAPSE_RATE = 6.0              # °C/km
LIMIAR_GEADA = 0.5            # dias/ano com Tmin < 0 °C (Lugo et al. 1999); sensibilidade 0,1 e 1
FUZZY = True
# frost model correction from GHCN-D stations (v02_frost_stations.py): Tmin_station ≈ Tmin_CHELSA + FROST_BIAS,
# daily sd ≈ FROST_K × ERA5-Land sd. None = not calibrated yet (b = 0, k from ERA5-Land itself)
FROST_BIAS = -2.4          # median station − CHELSA monthly Tmin, elevation-adjusted (1423 stations)
FROST_K = 1.05
METODO_HEXAGONO = "faixas"  # D9; "centroide" só na sensibilidade (V8)
REGIAO_POR = "corrigida"    # D17 (library 1.5.0, addendum 2): region from monotone latitude-corrected BT0; "termica" = sensitivity

# --- áreas (D7) -----------------------------------------------------------------------------------
# Lambert Azimutal Igual-Área centrada no domínio; conferir distorção no México e na Patagônia
CRS_AREA = "+proj=laea +lat_0=-10 +lon_0=-80 +datum=WGS84 +units=m +no_defs"

IDIOMAS = ["es", "pt", "en"]
BLOCO = 400_000


def nome_normal(var, periodo="atual"):
    """Nome do asset no Release (ler com release.vsi(nome))."""
    a, b = PERIODOS[periodo]
    return f"chelsa_{DOMINIO.lower()}_{var}_normal_{a}_{b}.tif"
