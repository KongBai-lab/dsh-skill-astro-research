"""NGC 188 成员复判 v2：在自行平面（mas/yr）做 DBSCAN 参数扫描，
与 CG2020 成员表（858 颗）比对 purity/completeness。
运行：python3 scripts/03_members.py
"""
import os
import numpy as np
from astropy.table import Table
from sklearn.cluster import DBSCAN
from collections import Counter

ROOT = os.path.join(os.path.dirname(__file__), "..")
g = Table.read(os.path.join(ROOT, "products", "ngc188_gaia_region.csv"))
t = Table.read(os.path.join(ROOT, "data", "ngc188_members.vot"))
ref = set(np.asarray(t["Source"], str))
src = np.asarray(g["Source"], str)

x = np.asarray(g["pmRA"], float)
y = np.asarray(g["pmDE"], float)
ok = np.isfinite(x) & np.isfinite(y)
X = np.column_stack([x[ok], y[ok]])

print(f"region stars: {len(g)}  (finite pm: {ok.sum()})  CG2020: {len(ref)}")
print(f"{'eps':>5} {'nclust':>7} {'largest':>8} {'purity':>7} {'compl':>7}")
best = None
for eps in [0.2, 0.3, 0.4, 0.5, 0.6, 0.8, 1.0, 1.5]:
    lab = DBSCAN(eps=eps, min_samples=30).fit_predict(X)
    cnt = Counter(lab[lab >= 0])
    if not cnt:
        print(f"{eps:>5} {0:>7} {0:>8}")
        continue
    q, n = cnt.most_common(1)[0]
    cand = set(src[ok][lab == q])
    inter = cand & ref
    pur = len(inter) / len(cand)
    comp = len(inter) / len(ref)
    print(f"{eps:>5} {len(cnt):>7} {n:>8} {pur:>7.2f} {comp:>7.2f}")
    if best is None or abs(n - len(ref)) < abs(best[1] - len(ref)):
        best = (eps, n, pur, comp, q)

eps, n, pur, comp, q = best
print(f"\nbest eps={eps}: largest={n}, purity={pur:.2f}, completeness={comp:.2f}")

# 用最优 eps 重跑并保存成员标签
lab = DBSCAN(eps=eps, min_samples=30).fit_predict(X)
out = g.copy()
out["member_dbscan"] = 0
out["member_dbscan"][ok] = (lab == q).astype(int)
out.write(os.path.join(ROOT, "products", "ngc188_gaia_members.csv"), format="csv", overwrite=True)
print("saved products/ngc188_gaia_members.csv")
