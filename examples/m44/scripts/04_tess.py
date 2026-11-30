"""M44 光变：TX Cnc（W UMa 食双星）TESS 光变 + 周期图 + 相位折叠。
运行：python3 scripts/04_tess.py
输出 products/txcnc_lc.csv、txcnc_folded.csv、txcnc_pg.csv
"""
import os
import numpy as np
import lightkurve as lk

ROOT = os.path.join(os.path.dirname(__file__), "..")
PROD = os.path.join(ROOT, "products")

sr = lk.search_lightcurve("TX Cnc", mission="TESS", author="SPOC")
print("results:", len(sr))
lc = sr[0].download()
print("lc:", lc, "points:", len(lc))

lc = lc.normalize().remove_nans().remove_outliers(sigma=5)
print("after clean:", len(lc), "median flux:", np.nanmedian(lc.flux.value))

t = np.asarray(lc.time.value, float)
f = np.asarray(lc.flux.value, float)
fe = np.asarray(lc.flux_err.value, float) if lc.flux_err is not None else np.full_like(f, np.nan)
ok = np.isfinite(t) & np.isfinite(f)
np.savetxt(os.path.join(PROD, "txcnc_lc.csv"),
           np.column_stack([t[ok], f[ok], fe[ok]]), delimiter=",",
           header="time_btjd,flux,flux_err", comments="", fmt="%.8f")

# 周期图（0.1–2 天）
pg = lc.to_periodogram(method="lombscargle", minimum_period=0.1, maximum_period=2.0)
period = float(pg.period_at_max_power.value) * 2.0  # W UMa 双极小 → 周期图抓半周期
print("best period: %.5f d  (power %.4f); using 2x = %.5f d"
      % (float(pg.period_at_max_power.value), float(pg.max_power), period))
np.savetxt(os.path.join(PROD, "txcnc_pg.csv"),
           np.column_stack([np.asarray(pg.period.value, float),
                            np.asarray(pg.power.value, float)]), delimiter=",",
           header="period_d,power", comments="", fmt="%.8f")

# 相位折叠
folded = lc.fold(period=period, normalize_phase=True)
ph = np.asarray(folded.phase.value, float)
ff = np.asarray(folded.flux.value, float)
ok2 = np.isfinite(ph) & np.isfinite(ff)
np.savetxt(os.path.join(PROD, "txcnc_folded.csv"),
           np.column_stack([ph[ok2], ff[ok2]]), delimiter=",",
           header="phase,flux", comments="", fmt="%.8f")
print("saved lc/pg/folded; period=%.4f d" % period)
