"""NGC 188 分析：2MASS 质量筛选 + CMD 表 + Gaia 天区 DBSCAN 成员复判
运行：python3 scripts/02_analysis.py
"""
import os
import numpy as np
from astropy.table import Table
from sklearn.cluster import DBSCAN
import pyvo

ROOT = os.path.join(os.path.dirname(__file__), "..")
DATA = os.path.join(ROOT, "data")
PROD = os.path.join(ROOT, "products")
os.makedirs(PROD, exist_ok=True)

log = []
def p(*a):
    s = " ".join(str(x) for x in a)
    print(s); log.append(s)

# ---------- 1) 匹配表质量筛选 ----------
t = Table.read(os.path.join(PROD, "ngc188_match.csv"))  # STILTS tcopy 产物（02_match_filter.sh）
p(f"matched: {len(t)} rows / 870 members")

qflg = np.char.strip(np.asarray(t["Qflg"]).astype(str))
cflg = np.char.strip(np.asarray(t["Cflg"]).astype(str))
good = (qflg == "AAA") & (cflg == "000")
p(f"Qflg=AAA & Cflg=000: {good.sum()} rows")

out = t.copy()
out["qflag_ok"] = good
out.write(os.path.join(PROD, "ngc188_members_2mass.csv"), format="csv", overwrite=True)

# ---------- 2) CMD 数据表（J-K vs K，质量筛选） ----------
cmd = Table()
cmd["Jmag"] = np.asarray(t["Jmag"], float)[good]
cmd["Hmag"] = np.asarray(t["Hmag"], float)[good]
cmd["Kmag"] = np.asarray(t["Kmag"], float)[good]
cmd["J_K"] = cmd["Jmag"] - cmd["Kmag"]
cmd["J_H"] = cmd["Jmag"] - cmd["Hmag"]
cmd.write(os.path.join(PROD, "ngc188_cmd.csv"), format="csv", overwrite=True)
p(f"CMD rows: {len(cmd)}; J-K median {np.nanmedian(cmd['J_K']):.2f}")

# ---------- 3) Gaia TAP 天区 + DBSCAN 复判 ----------
params = Table.read(os.path.join(DATA, "ngc188_params.vot"))
ra0 = float(params["RA_ICRS"][0]); de0 = float(params["DE_ICRS"][0])
p(f"center: {ra0:.3f}, {de0:.3f}")

# 用 VizieR I/355（Gaia DR3 主表）按天区取数（比 Gaia TAP 省事）
from astropy.coordinates import SkyCoord
from astroquery.vizier import Vizier
cc = SkyCoord(ra0, de0, unit="deg", frame="icrs")
vg = Vizier(columns=["Source", "RA_ICRS", "DE_ICRS", "Plx", "pmRA", "pmDE", "Gmag", "BP-RP", "RUWE"],
            column_filters={"Gmag": "<19", "RUWE": "<1.4", "Plx": ">0"},
            row_limit=-1, vizier_server="vizier.cfa.harvard.edu")
tg = vg.query_region(cc, radius="0.3 deg", catalog="I/355/gaiadr3")
g = tg["I/355/gaiadr3"]
p(f"Gaia DR3 region (VizieR I/355): {len(g)} sources")

X = np.column_stack([np.asarray(g["pmRA"], float),
                     np.asarray(g["pmDE"], float),
                     np.asarray(g["Plx"], float)])
ok = np.all(np.isfinite(X), axis=1)
Xs = (X[ok] - np.median(X[ok], 0)) / np.std(X[ok], 0)
lab = DBSCAN(eps=0.3, min_samples=20).fit_predict(Xs)

# 最大簇 = 星团候选
from collections import Counter
cnt = Counter(lab[lab >= 0])
if cnt:
    best, nbest = cnt.most_common(1)[0]
    p(f"DBSCAN: {len(cnt)} clusters, largest={nbest} stars (label {best})")
else:
    best, nbest = -1, 0
    p("DBSCAN: no cluster found")

g["cluster_label"] = -1
g["cluster_label"][ok] = lab
g.write(os.path.join(PROD, "ngc188_gaia_region.csv"), format="csv", overwrite=True)

# 与 CG2020 成员表比对（Source == source_id）
if nbest:
    cand = set(np.asarray(g["Source"], str)[np.where(g["cluster_label"] == best)[0]])
    ref = set(np.asarray(t["Source"], str))
    inter = cand & ref
    p(f"overlap: {len(inter)} / candidate {len(cand)} / CG2020 {len(ref)}")
    p(f"purity={len(inter)/len(cand):.2f}  completeness={len(inter)/len(ref):.2f}")

with open(os.path.join(ROOT, "_tmp", "run.log"), "w") as f:
    f.write("\n".join(log) + "\n")
