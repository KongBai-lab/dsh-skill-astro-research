"""NGC 188 综合结构/运动学分析（纯现有数据，不装新包）
- GMM 成员精判（pmRA/pmDE/Plx 三维）
- 径向密度剖面 + King 拟合、半质量半径
- 质量分层（亮星 vs 暗星）
- 运动学：RV 速度弥散、动力学质量、弛豫时间
- 视差距离
运行：python3 scripts/05_structure.py
"""
import os
import numpy as np
from astropy.table import Table
from astropy.coordinates import SkyCoord
import astropy.units as u
from sklearn.mixture import GaussianMixture
from scipy.optimize import curve_fit
from scipy.stats import ks_2samp

ROOT = os.path.join(os.path.dirname(__file__), "..")
PROD = os.path.join(ROOT, "products")
log = []
def p(*a):
    s = " ".join(str(x) for x in a)
    print(s); log.append(s)

region = Table.read(os.path.join(PROD, "ngc188_gaia_region.csv"))
params = Table.read(os.path.join(ROOT, "data", "ngc188_params.vot"))
members = Table.read(os.path.join(ROOT, "data", "ngc188_members.vot"))

ra0, de0 = float(params["RA_ICRS"][0]), float(params["DE_ICRS"][0])
DIST = float(params["dmode"][0]) / 1000.0  # kpc
p(f"center {ra0:.3f} {de0:.3f}  dist {DIST:.3f} kpc")

# ---------- 1) GMM 成员精判 ----------
x = np.column_stack([np.asarray(region["pmRA"], float),
                     np.asarray(region["pmDE"], float),
                     np.asarray(region["Plx"], float)])
ok = np.all(np.isfinite(x), axis=1)
X = x[ok]
gmm = GaussianMixture(n_components=3, covariance_type="full",
                      random_state=42, n_init=5, reg_covar=1e-4).fit(X)
centers = gmm.means_
# 星团成分：pm≈(-2.3,-0.96), Plx≈0.54
score = (centers[:, 0] + 2.3) ** 2 + (centers[:, 1] + 0.96) ** 2 + ((centers[:, 2] - 0.54) / 0.2) ** 2
comp = int(np.argmin(score))
p(f"GMM components (pmRA,pmDE,Plx):")
for i, c in enumerate(centers):
    p(f"  [{i}] {c[0]:7.2f} {c[1]:7.2f} {c[2]:6.3f}  w={gmm.weights_[i]:.3f}" + ("  <- cluster" if i == comp else ""))
prob = np.zeros(len(region)); prob[ok] = gmm.predict_proba(X)[:, comp]
region["gmm_prob"] = prob
region["member_gmm"] = (prob >= 0.5).astype(int)
region.write(os.path.join(PROD, "ngc188_members_gmm.csv"), format="csv", overwrite=True)

ref = set(np.asarray(members["Source"], str))
src = np.asarray(region["Source"], str)
cand = set(src[region["member_gmm"] == 1])
inter = cand & ref
p(f"GMM members: {len(cand)}  overlap {len(inter)}  purity {len(inter)/max(len(cand),1):.2f}  completeness {len(inter)/len(ref):.2f}")

# ---------- 2) 空间结构 ----------
mem = region[region["member_gmm"] == 1]
c = SkyCoord(np.asarray(mem["RA_ICRS"], float)*u.deg, np.asarray(mem["DE_ICRS"], float)*u.deg)
c0 = SkyCoord(ra0*u.deg, de0*u.deg)
r_arcmin = c.separation(c0).arcmin

bins = np.arange(0, 30.5, 2.0)
n, _ = np.histogram(r_arcmin, bins)
area = np.pi * (bins[1:]**2 - bins[:-1]**2)
sigma = n / area
rc_bin = 0.5 * (bins[1:] + bins[:-1])
sel = n > 0
def king(r, rc, rt, A):
    return A * (1.0/np.sqrt(1+(r/rc)**2) - 1.0/np.sqrt(1+(rt/rc)**2))**2
try:
    popt, _ = curve_fit(king, rc_bin[sel], sigma[sel], p0=[1.0, 30.0, np.max(sigma)*10],
                        bounds=([0.1, 3.0, 0.0], [10.0, 300.0, np.inf]), maxfev=20000)
    rc_fit, rt_fit, A_fit = popt
    p(f"King fit: rc={rc_fit:.2f}' rt={rt_fit:.2f}' A={A_fit:.1f}")
except Exception as e:
    rc_fit, rt_fit = float("nan"), float("nan")
    p(f"King fit failed: {e}")

rh_arcmin = float(np.median(r_arcmin))
rh_pc = rh_arcmin / 60.0 * np.pi / 180.0 * DIST * 1000.0
p(f"half-mass radius (member median): {rh_arcmin:.2f}' = {rh_pc:.2f} pc")

out = Table()
out["r_arcmin"] = rc_bin; out["n"] = n; out["sigma_arcmin2"] = sigma
out.write(os.path.join(PROD, "ngc188_density_profile.csv"), format="csv", overwrite=True)

# ---------- 3) 质量分层 ----------
gmag = np.asarray(mem["Gmag"], float)
bright = gmag < 14.0
faint = gmag > 15.0
rh_b = float(np.median(r_arcmin[bright])) if bright.sum() > 10 else float("nan")
rh_f = float(np.median(r_arcmin[faint])) if faint.sum() > 10 else float("nan")
ks = ks_2samp(r_arcmin[bright], r_arcmin[faint]) if bright.sum() > 10 and faint.sum() > 10 else None
p(f"mass segregation: bright(G<14) n={bright.sum()} r_h={rh_b:.2f}' | faint(G>15) n={faint.sum()} r_h={rh_f:.2f}'" + (f" | KS p={ks.pvalue:.2e}" if ks else ""))

# ---------- 4) 运动学 ----------
rv = np.asarray(members["RV"], float)
rv = rv[np.isfinite(rv) & (np.abs(rv) > 1) & (np.abs(rv) < 150)]
sigma_v = 1.4826 * np.median(np.abs(rv - np.median(rv))) if len(rv) > 10 else float("nan")
p(f"RV: n={len(rv)} median={np.median(rv):.1f} km/s  sigma={sigma_v:.1f} km/s")
G = 4.300917e-3  # pc (km/s)^2 / Msun
m_dyn = 10.0 * sigma_v**2 * rh_pc / G if np.isfinite(sigma_v) else float("nan")
t_cross = rh_pc / sigma_v * 0.978 if np.isfinite(sigma_v) else float("nan")  # Myr
n_mem = int((region["member_gmm"] == 1).sum())
t_relax = 0.1 * n_mem / np.log(n_mem) * t_cross if np.isfinite(t_cross) else float("nan")
p(f"dynamical mass (eta=10): {m_dyn:.2e} Msun | t_cross={t_cross:.2f} Myr | t_relax={t_relax:.2f} Myr")

# ---------- 5) 视差距离 ----------
plx = np.asarray(mem["Plx"], float)
d_plx = 1.0 / np.median(plx) if np.median(plx) > 0 else float("nan")
p(f"parallax distance: {d_plx:.3f} kpc (CG2020 dmode {DIST:.3f} kpc)")

# ---------- 汇总 ----------
summary = Table()
summary["param"] = ["center_ra","center_de","dist_kpc","gmm_members","gmm_purity","gmm_completeness",
                    "king_rc_arcmin","king_rt_arcmin","rh_arcmin","rh_pc","rh_bright","rh_faint",
                    "rv_median","rv_sigma","m_dyn","t_cross","t_relax","plx_distance_kpc"]
summary["value"] = [f"{ra0:.4f}", f"{de0:.4f}", f"{DIST:.3f}", str(len(cand)), f"{len(inter)/max(len(cand),1):.2f}",
                    f"{len(inter)/len(ref):.2f}", f"{rc_fit:.2f}", f"{rt_fit:.2f}", f"{rh_arcmin:.2f}", f"{rh_pc:.2f}",
                    f"{rh_b:.2f}", f"{rh_f:.2f}", f"{np.median(rv):.1f}", f"{sigma_v:.1f}", f"{m_dyn:.3e}",
                    f"{t_cross:.2f}", f"{t_relax:.2f}", f"{d_plx:.3f}"]
summary.write(os.path.join(PROD, "ngc188_summary.csv"), format="csv", overwrite=True)

with open(os.path.join(ROOT, "_tmp", "structure.log"), "w") as f:
    f.write("\n".join(log) + "\n")
p("saved products/ngc188_members_gmm.csv, ngc188_density_profile.csv, ngc188_summary.csv")
