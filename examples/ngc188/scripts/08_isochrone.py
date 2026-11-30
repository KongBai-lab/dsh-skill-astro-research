"""NGC 188 MIST 等时线：生成 age=7 Gyr、[Fe/H]=0、d=1.864 kpc、Av=0 的等时线，
输出 products/ngc188_mist_iso.csv（供 CMD 叠加）。
运行：python3 scripts/08_isochrone.py
"""
import os
import numpy as np
from isochrones import get_ichrone

ROOT = os.path.join(os.path.dirname(__file__), "..")
PROD = os.path.join(ROOT, "products")

iso = get_ichrone("mist", bands=["J", "H", "K"])
print("isochrone object:", type(iso).__name__)
try:
    print("grid dir:", iso.model_grid.get_directory_path(), flush=True)
    print("grid tarball:", iso.model_grid.get_tarball_file(), flush=True)
except Exception as e:
    print("path diag fail:", e, flush=True)

ic = iso.isochrone(age=7.0, feh=0.0, distance=1864.0, AV=0.0)
df = ic.df
print("columns:", list(df.columns)[:30])
print("rows:", len(df))

# 取 2MASS 波段（列名可能是 J/H/K 或 2MASS_J）
def pick(cands):
    for c in cands:
        if c in df.columns:
            return c
    return None

j = pick(["J", "2MASS_J", "Jmag"])
h = pick(["H", "2MASS_H", "Hmag"])
k = pick(["K", "2MASS_K", "Kmag"])
print("bands:", j, h, k)

out = np.column_stack([np.asarray(df[k], float), np.asarray(df[j], float) - np.asarray(df[k], float)])
np.savetxt(os.path.join(PROD, "ngc188_mist_iso.csv"),
           out, delimiter=",", header="Kmag,J_K", comments="", fmt="%.4f")
print("saved products/ngc188_mist_iso.csv", out.shape)
