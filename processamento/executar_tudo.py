# -*- coding: utf-8 -*-
"""Roda a cadeia completa, em ordem. Uso: python executar_tudo.py [etapa_inicial]
(ex.: python executar_tudo.py p04 para recomeçar da classificação).
Etapas ainda não escritas são puladas com aviso."""
import importlib.util
import runpy
import sys
import time

ETAPAS = ["p00_externos", "p01_baixar_clima", "p02_normais", "p03_limites", "p04_classificar", "p04b_geada",
          "p05_estabilidade", "p06_unidades", "p07_camadas", "p08_validacao", "p09_tendencias", "p10_artigo"]

inicio = sys.argv[1] if len(sys.argv) > 1 else "p00"
for e in ETAPAS[[i for i, x in enumerate(ETAPAS) if x.startswith(inicio)][0]:]:
    if importlib.util.find_spec(e) is None:
        print(f"(pulando {e}: ainda não existe)", flush=True)
        continue
    t = time.time()
    print(f"\n===== {e} =====", flush=True)
    runpy.run_module(e, run_name="__main__")
    print(f"----- {e}: {time.time() - t:.0f} s", flush=True)
