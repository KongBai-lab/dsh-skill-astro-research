"""NGC 188 MIST 等时线（直接读 MIST .iso.cmd，绕开 isochrones 的 BC 表）
age=7 Gyr, [Fe/H]=0, d=1.864 kpc (mu=11.35), Av=0
输出 products/ngc188_mist_iso.csv（Kmag, J_K）
"""
import glob
import os
import numpy as np

ROOT = os.path.join(os.path.dirname(__file__), "..")
ISO = os.path.join(ROOT, "_iso", "ubvri", "MIST_v1.2_vvcrit0.4_UBVRIplus")
PROD = os.path.join(ROOT, "products")

f = sorted(glob.glob(os.path.join(ISO, "*feh_p0.00*")))[0]
lines = open(f).readlines()
hdr = next(i for i, ln in enumerate(lines) if ln.lstrip("#").strip().startswith("EEP"))
names = lines[hdr].lstrip("#").split()
print("file:", os.path.basename(f), "cols:", len(names), "header row:", hdr)

data = np.loadtxt(f, skiprows=hdr + 1)
age = data[:, names.index("log10_isochrone_age_yr")]
j = data[:, names.index("2MASS_J")]
ks = data[:, names.index("2MASS_Ks")]

target = np.log10(7e9)  # 7 Gyr
uniq = np.unique(age)
a0 = uniq[np.argmin(np.abs(uniq - target))]
print("target log age %.4f -> selected %.4f (%.2f Gyr)" % (target, a0, 10**a0 / 1e9))

sel = np.abs(age - a0) < 1e-6
mu = 5 * np.log10(1864.0) - 5.0
ks_app = ks[sel] + mu
jk = j[sel] - ks[sel]
mass = data[sel, names.index("initial_mass")]
ok = np.isfinite(jk) & np.isfinite(ks_app) & (ks_app < 16) & (ks_app > 0)

out = np.column_stack([ks_app[ok], jk[ok], mass[ok]])
np.savetxt(os.path.join(PROD, "ngc188_mist_iso.csv"), out,
           delimiter=",", header="Kmag,J_K,mass", comments="", fmt="%.4f")
print("saved products/ngc188_mist_iso.csv", out.shape, "mu=%.2f" % mu)
