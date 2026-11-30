"""M44 光变图 v2：光变/折叠做分 bin 平均（点+误差棒），周期图细线。
"""
import csv
import math
import os
import sys

sys.path.insert(0, "sciplot-tools")
for m in list(sys.modules):
    if m == "sciplot" or m == "raster" or m.startswith("sci"):
        sys.modules.pop(m, None)

from sciplot import Figure, plot_series

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROD = BASE + "/products"
FIGS = BASE + "/figs"


def rows(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def col(rs, name):
    out = []
    for r in rs:
        try:
            out.append(float(r[name]))
        except (KeyError, ValueError):
            out.append(float("nan"))
    return out


def bin_avg(xs, ys, nbins, lo, hi):
    bw = (hi - lo) / nbins
    s = [0.0] * nbins; q = [0.0] * nbins; n = [0] * nbins
    for x, y in zip(xs, ys):
        if not (math.isfinite(x) and math.isfinite(y)) or not (lo <= x < hi):
            continue
        i = int((x - lo) / bw)
        if 0 <= i < nbins:
            s[i] += y; q[i] += y * y; n[i] += 1
    ox, oy, oe = [], [], []
    for i in range(nbins):
        if n[i] < 2:
            continue
        m = s[i] / n[i]
        var = max(q[i] / n[i] - m * m, 0.0) * n[i] / (n[i] - 1)
        ox.append(lo + (i + 0.5) * bw)
        oy.append(m)
        oe.append(math.sqrt(var) / math.sqrt(n[i]))
    return ox, oy, oe


lc = rows(PROD + "/txcnc_lc.csv")
t, f = col(lc, "time_btjd"), col(lc, "flux")
ok = [(a, b) for a, b in zip(t, f) if math.isfinite(a) and math.isfinite(b)]
t0 = ok[0][0]
xs = [a - t0 for a, _ in ok]
ys = [b for _, b in ok]
sel = [(a, b) for a, b in zip(xs, ys) if a <= 0.8]

fig = Figure(profile="nature", size="double")
ax = fig.axes(xlim=(0, 0.8), ylim=(0.84, 1.16),
              xlabel="Time (BTJD $-$ %.2f, first 0.8 d)" % t0, ylabel="Normalized flux")
plot_series(ax, [p[0] for p in sel], [p[1] for p in sel], marker="circle",
            ms_pt=0.7, lw_pt=0.0, color="#005AB5", linestyle="none")
ax.draw(); print(fig.report()); fig.save(FIGS + "/m44_txcnc_lc.png")

fold = rows(PROD + "/txcnc_folded.csv")
ph, ff = col(fold, "phase"), col(fold, "flux")
bx2, by2, be2 = bin_avg(ph, ff, 200, -0.5, 0.5)
fig = Figure(profile="nature", size="double")
ax = fig.axes(xlim=(-0.5, 0.5), ylim=(0.84, 1.16),
              xlabel="Phase (P = 0.3830 d)", ylabel="Normalized flux")
plot_series(ax, bx2, by2, yerr=be2, marker="circle", ms_pt=1.2, lw_pt=0.6,
            color="#005AB5", linestyle="-")
ax.draw(); print(fig.report()); fig.save(FIGS + "/m44_txcnc_folded.png")

pg = rows(PROD + "/txcnc_pg.csv")
per, pw = col(pg, "period_d"), col(pg, "power")
pts2 = [(a, b) for a, b in zip(per, pw) if math.isfinite(a) and math.isfinite(b)]
fig = Figure(profile="nature", size="single")
ax = fig.axes(xlim=(0.1, 2.0), ylim=(0, max(b for _, b in pts2) * 1.12),
              xlabel="Period (d)", ylabel="Lomb–Scargle power")
plot_series(ax, [p[0] for p in pts2], [p[1] for p in pts2], marker="none",
            color="#D55E00", lw_pt=0.9, linestyle="-")
ax.draw(); print(fig.report()); fig.save(FIGS + "/m44_txcnc_pg.png")
print("done")
