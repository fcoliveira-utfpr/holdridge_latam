# -*- coding: utf-8 -*-
"""Runs the full chain, in order. Usage: python run_all.py [first_step]
(e.g. python run_all.py p04 to restart from the classification).
Steps not written yet are skipped with a notice."""
import importlib.util
import runpy
import sys
import time

STEPS = ["p00_external", "p01_download_climate", "p02_normals", "p03_boundaries", "p04_classify", "p04b_frost",
         "p05_stability", "p06_units", "p07_layers", "p08_validation", "p09_trends", "p10_article"]

first = sys.argv[1] if len(sys.argv) > 1 else "p00"
for step in STEPS[[i for i, x in enumerate(STEPS) if x.startswith(first)][0]:]:
    if importlib.util.find_spec(step) is None:
        print(f"(skipping {step}: does not exist yet)", flush=True)
        continue
    t = time.time()
    print(f"\n===== {step} =====", flush=True)
    runpy.run_module(step, run_name="__main__")
    print(f"----- {step}: {time.time() - t:.0f} s", flush=True)
