"""NGC 188 CMD 进阶：光度函数 + 主序脊线 + 双星候选（粗判）
运行：python3 scripts/06_cmd_advanced.py
"""
import os
import numpy as np
from astropy.table import Table

ROOT = os.path.join(os.path.dirname(__file__), "..")
PROD = os.path.join(ROOT, "products")

cmd = Table.read(os.path.join(PROD, "ngc188_cmd.csv"))
k = np.asarray(cmd["Kmag"], float)
jk = np.asarray(cmd["J_K"], float)
ok = np.isfinite(k) & np.isfinite(jk)
k, jk = k[ok], jk[ok]
print(f"CMD stars: {len(k)}")

# 1) 光度函数（K 直方图，0.5 mag bin）
bins = np.arange(7.0, 15.5, 0.5)
n, _ = np.histogram(k, bins)
lf = Table()
lf["K_center"] = 0.5 * (bins[1:] + bins[:-1])
lf["N"] = n
lf.write(os.path.join(PROD, "ngc188_lf.csv"), format="csv", overwrite=True)
print("LF bins:", list(zip(np.round(lf['K_center'],1), lf['N'])))

# 2) 主序脊线：K 每 0.5 mag 的 J-K 中位数
centers, med = [], []
for i in range(len(bins)-1):
    m = (k >= bins[i]) & (k < bins[i+1])
    if m.sum() >= 5:
        centers.append(0.5*(bins[i]+bins[i+1]))
        med.append(np.median(jk[m]))
centers = np.array(centers); med = np.array(med)
ridge = np.interp(k, centers, med)   # 每个星的脊线颜色
djk = jk - ridge

# 3) 双星候选（粗判）：同 K 下比脊线红 0.05-0.2 mag，且整体偏亮（K 相对脊线）
#    简化为：color 偏移 > 0.08 且 < 0.25 的星（主序右侧平行序列）
bin_cand = (djk > 0.08) & (djk < 0.25)
frac = bin_cand.sum() / len(k)
print(f"binary candidates (rough, |dJK| 0.08-0.25): {bin_cand.sum()} ({frac*100:.1f}%)")

out = Table()
out["Kmag"] = k; out["J_K"] = jk; out["dJK_ridge"] = djk; out["binary_cand"] = bin_cand.astype(int)
out.write(os.path.join(PROD, "ngc188_cmd_advanced.csv"), format="csv", overwrite=True)
print("saved products/ngc188_lf.csv, ngc188_cmd_advanced.csv")
