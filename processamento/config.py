# -*- coding: utf-8 -*-
"""Shared configuration of holdridge_latam (Holdridge life zones of continental Latin America).

Same basis as the ClimaTec series (CL · AR · PY · BR): CHELSA V2.1 monthly, block processing, GADM 4.1.
See plan.md (decisions D1–D8) and memoria_projeto.md (current state).

Domain (D1): Mexico + Central America + continental South America; Antilles and oceanic islands excluded.
The proof of concept runs first on Costa Rica (DOMAIN = "CRI").

Data contract: Release asset names, raster tag keys (e.g. "escala") and the CSV names/columns in dados/ predate the
English translation of the code (D15) and are kept as they are, so published outputs stay readable.
"""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "dados_brutos"                   # transit only (_tmp); heavy data live in the Release
NATIONAL_MAPS_DIR = ROOT / "mapas_nacionais"
LOGS_DIR = ROOT / "logs"

# --- domain ---------------------------------------------------------------------------------------
# Countries (ISO3) of the full domain (D1): 21 units
COUNTRIES_CA = ["MEX", "GTM", "BLZ", "SLV", "HND", "NIC", "CRI", "PAN"]
COUNTRIES_SA = ["COL", "VEN", "GUY", "SUR", "GUF", "ECU", "PER", "BOL", "BRA", "PRY", "URY", "ARG", "CHL"]
COUNTRIES = COUNTRIES_CA + COUNTRIES_SA

# bbox (west, south, east, north) with a ~0.5° margin
BBOX = {
    "LATAM": (-118.0, -57.0, -34.0, 33.3),   # Baja California → Tierra del Fuego; Ponta do Seixas
    "CRI": (-86.4, 7.5, -82.0, 11.7),        # continental Costa Rica (without Isla del Coco)
}
# "CRI" (proof of concept) or "LATAM"; HOLDRIDGE_DOMINIO is the pre-translation name, still accepted
DOMAIN = os.environ.get("HOLDRIDGE_DOMAIN", os.environ.get("HOLDRIDGE_DOMINIO", "CRI"))
WEST, SOUTH, EAST, NORTH = BBOX[DOMAIN]

# Oceanic islands excluded (D1): polygon parts farther than ISLAND_DIST_KM from the mainland leave the mask;
# the boxes below make sure the known ones are out even if the distance rule changes
ISLAND_DIST_KM = 100
# whole first-level units excluded (Caribbean islands; Antilles out by D1)
ADM1_EXCLUDE = ["San Andrés y Providencia", "Dependencias Federales"]
ISLANDS_EXCLUDE = {
    "Isla Guadalupe (MX)": (-118.5, 28.7, -118.0, 29.3),
    "Revillagigedo (MX)": (-115.0, 18.0, -110.5, 19.6),
    "Clipperton/Alijos (MX)": (-115.9, 24.8, -115.6, 25.1),
    "Isla del Coco (CR)": (-87.2, 5.4, -86.9, 5.7),
    "Malpelo (CO)": (-81.7, 3.9, -81.5, 4.1),
    "San Andrés and Providencia (CO)": (-82.0, 12.0, -78.0, 16.5),
    "Galápagos (EC)": (-92.5, -1.6, -89.0, 1.8),
    "Juan Fernández (CL)": (-81.0, -34.0, -78.6, -33.4),
    "Desventuradas (CL)": (-80.3, -26.5, -79.8, -26.2),
    "Islas del Cisne (HN)": (-84.0, 17.3, -83.8, 17.5),
}

# --- climate --------------------------------------------------------------------------------------
VARIABLES = ["tas", "pr", "pet", "tasmin"]   # tasmin: frost line (p04b)
PERIODS = {"current": (1991, 2020), "reference": (1961, 1990)}
TREND = {"main": (1981, 2024), "supplementary": (1951, 2024)}

BASE_URL = ("https://os.unil.cloud.switch.ch/chelsa02/chelsa/global/monthly/"
            "{var}/{year}/CHELSA_{var}_{month:02d}_{year}_V.2.1.tif")

# --- Holdridge (3.0) ------------------------------------------------------------------------------
LAPSE_RATE = 6.0              # °C/km
# days/yr with Tmin < 0 °C (Lugo et al. 1999); sensitivity 0.1 and 1 via HOLDRIDGE_FROST_THRESHOLD (p04 variants)
FROST_THRESHOLD = float(os.environ.get("HOLDRIDGE_FROST_THRESHOLD", "0.5"))
FUZZY = True
# frost model correction from GHCN-D stations (v02_frost_stations.py): Tmin_station ≈ Tmin_CHELSA + FROST_BIAS,
# daily sd ≈ FROST_K × ERA5-Land sd. None = not calibrated yet (b = 0, k from ERA5-Land itself)
FROST_BIAS = -2.4          # median station − CHELSA monthly Tmin, elevation-adjusted (1423 stations)
FROST_K = 1.05
# since 10/12/2026: regional bias field frost_bias_<dom>_1991_2020.tif (v02c_frost_bias_field.py, with its own k);
# False = scalar FROST_BIAS/FROST_K above (kept as sensitivity: frost_days_latam_1991_2020_b-2.4.tif)
FROST_BIAS_FIELD = True
HEXAGON_METHOD = "faixas"   # D9 (library value: hexagon by belts); "centroide" only in the sensitivity (V8)
REGION_BY = "corrigida"     # D17 (library 1.5.0, addendum 2): region from monotone latitude-corrected BT0; "termica" = sensitivity

# --- areas (D7) -----------------------------------------------------------------------------------
# Lambert azimuthal equal-area centred on the domain; check distortion in Mexico and Patagonia
CRS_AREA = "+proj=laea +lat_0=-10 +lon_0=-80 +datum=WGS84 +units=m +no_defs"

LANGUAGES = ["es", "pt", "en"]
BLOCK = 400_000


def normal_name(var, period="current"):
    """Release asset name of a climate normal (read with release.vsi(name))."""
    a, b = PERIODS[period]
    return f"chelsa_{DOMAIN.lower()}_{var}_normal_{a}_{b}.tif"
