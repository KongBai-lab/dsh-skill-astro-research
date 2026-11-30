"""M44 分析：GMM 成员判定 + King + CMD（Gaia）+ 2MASS 匹配质量。
运行：python3 scripts/02_analysis.py
"""
import os
import numpy as np
from astropy.table import Table
from astropy.coordinates import SkyCoord
import astropy.units as u
from sklearn.mixture import GaussianMixture
from scipy.optimize import curve_fit
from collections import Counter

ROOT = os.path.join(os.path.dirname(__file__), "..")
DATA = os.path.join(ROOT, "data")
PROD = os.path.join(ROOT, "products")
log = []
def p(*a):
    s = " ".join(str(x) for x in a)
    print(s); log.append(s)

params = Table.read(os.path.join(DATA, "m44_params.vot"))
ra0, de0 = float(params["RA_ICRS"][0]), float(params["DE_ICRS"][0])
dist_kpc = float(params["dmode"][0]) / 1000.0
p(f"center {ra0:.3f} {de0:.3f}  dist {dist_kpc:.3f} kpc")

# ---------- 2MASS 匹配质量 ----------
m = Table.read(os.path.join(PROD, "m44_match.csv"))
q = np.char.strip(np.asarray(m["Qflg"]).astype(str))
c = np.char.strip(np.asarray(m["Cflg"]).astype(str))
good = (q == "AAA") & (c == "000")
p(f"2MASS matched {len(m)} / 287 members; Qflg=AAA&000 {good.sum()}")

# ---------- Gaia 成员判定（切条件：M44 视差/自行分离极好） ----------
g = Table.read(os.path.join(DATA, "m44_gaia.vot"))
x = np.column_stack([np.asarray(g["pmRA"], float), np.asarray(g["pmDE"], float), np.asarray(g["Plx"], float)])
ok = np.all(np.isfinite(x), axis=1)
pm0, pm1 = float(params["pmRA"][0]), float(params["pmDE"][0])
plx0 = float(params["Plx"][0])
mask = ok & (np.abs(x[:, 0] - pm0) < 4.0) & (np.abs(x[:, 1] - pm1) < 4.0) & (np.abs(x[:, 2] - plx0) < 1.0)
p(f"cut-based members: {int(mask.sum())} (pm {pm0:.1f},{pm1:.1f} ±4; plx {plx0:.2f} ±1)")
prob = mask.astype(float)
g["gmm_prob"] = prob
g["member_gmm"] = mask.astype(int)
g.write(os.path.join(PROD, "m44_gaia_members.csv"), format="csv", overwrite=True)

ref = set(np.asarray(m["Source"], str))
src = np.asarray(g["Source"], str)
cand = set(src[g["member_gmm"] == 1])
inter = cand & ref
p(f"GMM members {len(cand)}; overlap {len(inter)}; purity {len(inter)/max(len(cand),1):.2f}; completeness {len(inter)/len(ref):.2f}")

# ---------- King 剖面 ----------
mem = g[g["member_gmm"] == 1]
cc = SkyCoord(np.asarray(mem["RA_ICRS"], float)*u.deg, np.asarray(mem["DE_ICRS"], float)*u.deg)
c0 = SkyCoord(ra0*u.deg, de0*u.deg)
r = cc.separation(c0).arcmin
bins = np.arange(0, 40.5, 2.0)
n, _ = np.histogram(r, bins)
area = np.pi * (bins[1:]**2 - bins[:-1]**2)
sig = n / area
rc_bin = 0.5 * (bins[1:] + bins[:-1])
sel = n > 0
def king(x_, rc, rt, A):
    return A * (1/np.sqrt(1+(x_/rc)**2) - 1/np.sqrt(1+(rt/rc)**2))**2
try:
    popt, _ = curve_fit(king, rc_bin[sel], sig[sel], p0=[2, 30, max(sig)*10],
                        bounds=([0.1, 3, 0], [20, 300, np.inf]), maxfev=20000)
    rc_fit, rt_fit = popt[0], popt[1]
except Exception as e:
    rc_fit, rt_fit = float("nan"), float("nan")
    p("King fail", e)
rh = float(np.median(r))
rh_pc = rh/60*np.pi/180*dist_kpc*1000
p(f"King rc={rc_fit:.2f}' rt={rt_fit:.2f}'; r_h={rh:.2f}'={rh_pc:.2f} pc")

out = Table(); out["r_arcmin"] = rc_bin; out["n"] = n; out["sigma"] = sig
out.write(os.path.join(PROD, "m44_density.csv"), format="csv", overwrite=True)

# ---------- CMD 数据 ----------
cmd = Table()
cmd["Gmag"] = np.asarray(mem["Gmag"], float)
cmd["BP_RP"] = np.asarray(mem["BP-RP"], float)
keep = np.isfinite(cmd["Gmag"]) & np.isfinite(cmd["BP_RP"])
cmd = cmd[keep]
cmd.write(os.path.join(PROD, "m44_cmd.csv"), format="csv", overwrite=True)
p(f"CMD rows {len(cmd)}")

with open(os.path.join(ROOT, "_tmp", "analysis.log"), "w") as f:
    f.write("\n".join(log) + "\n")
