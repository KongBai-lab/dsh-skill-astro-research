"""M44 图（sciplot，精修版）。双栏尺寸、小点、场星淡灰。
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

BLUE, GRAY = "#005AB5", "#CFCFCF"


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


def fin(a, b):
    return [(x, y) for x, y in zip(a, b) if math.isfinite(x) and math.isfinite(y)]


reg = rows(PROD + "/m44_gaia_members.csv")
mem = [r for r in reg if r.get("member_gmm") == "1"]
fld = [r for r in reg if r.get("member_gmm") != "1"]

# 1) 空间分布
fig = Figure(profile="nature", size="double")
ax = fig.axes(xlim=(128.9, 131.3), ylim=(18.9, 20.4),
              xlabel="R.A. (deg)", ylabel="Decl. (deg)")
plot_series(ax, col(fld, "RA_ICRS"), col(fld, "DE_ICRS"), marker="cross",
            ms_pt=1.0, color=GRAY, linestyle="none")
plot_series(ax, col(mem, "RA_ICRS"), col(mem, "DE_ICRS"), marker="circle",
            ms_pt=2.2, color=BLUE, linestyle="none")
ax.legend([{"kind": "marker", "color": GRAY, "label": "Field", "marker": "cross"},
           {"kind": "marker", "color": BLUE, "label": "GMM member", "marker": "circle"}],
          loc="upper right")
ax.draw(); print(fig.report()); fig.save(FIGS + "/m44_sky.png")

# 2) 自行平面
fig = Figure(profile="nature", size="double")
ax = fig.axes(xlim=(-58, 12), ylim=(-38, 14),
              xlabel="$\\mu_\\alpha$ (mas yr$^{-1}$)", ylabel="$\\mu_\\delta$ (mas yr$^{-1}$)")
plot_series(ax, col(fld, "pmRA"), col(fld, "pmDE"), marker="cross",
            ms_pt=1.0, color=GRAY, linestyle="none")
plot_series(ax, col(mem, "pmRA"), col(mem, "pmDE"), marker="circle",
            ms_pt=2.2, color=BLUE, linestyle="none")
ax.legend([{"kind": "marker", "color": GRAY, "label": "Field", "marker": "cross"},
           {"kind": "marker", "color": BLUE, "label": "GMM member", "marker": "circle"}],
          loc="upper right")
ax.draw(); print(fig.report()); fig.save(FIGS + "/m44_pm.png")

# 3) 视差分布
def hist(vals, edges):
    xs, ys = [], []
    for i in range(len(edges) - 1):
        n = sum(1 for v in vals if math.isfinite(v) and edges[i] <= v < edges[i + 1])
        xs.append(0.5 * (edges[i] + edges[i + 1])); ys.append(n)
    return xs, ys

edges = [0, 0.5, 1, 2, 3, 4, 4.5, 5, 5.5, 6, 7, 8, 10]
xm, ym = hist(col(mem, "Plx"), edges); xf, yf = hist(col(fld, "Plx"), edges)


def step(bins, counts):
    xs_, ys_ = [], []
    for i in range(len(counts)):
        xs_ += [bins[i], bins[i + 1]]
        ys_ += [counts[i], counts[i]]
    return xs_, ys_


fig = Figure(profile="nature", size="double")
ax = fig.axes(xlim=(0, 10), ylim=(0, max(max(ym), 1) * 1.15), xlabel="Parallax (mas)", ylabel="N")
sx, sy = step(edges, ym); fx, fy = step(edges, yf)
plot_series(ax, sx, sy, marker="none", color=BLUE, lw_pt=1.2, linestyle="-")
plot_series(ax, fx, fy, marker="none", color=GRAY, lw_pt=1.0, linestyle="--")
ax.legend([{"kind": "line", "color": BLUE, "label": "Member", "dash": None},
           {"kind": "line", "color": GRAY, "label": "Field", "dash": (5, 3)}],
          loc="upper right")
ax.draw(); print(fig.report()); fig.save(FIGS + "/m44_parallax.png")

# 4) Gaia CMD
cmd = rows(PROD + "/m44_cmd.csv")
g = col(cmd, "Gmag"); bp = col(cmd, "BP_RP")
pts = fin(bp, g)
fig = Figure(profile="nature", size="double")
ax = fig.axes(xlim=(0.25, 2.35), ylim=(4.5, 17.2), invert_y=True,
              xlabel="$G_{\\rm BP}-G_{\\rm RP}$ (mag)", ylabel="$G$ (mag)")
plot_series(ax, [p[0] for p in pts], [p[1] for p in pts], marker="circle",
            ms_pt=2.0, color=BLUE, linestyle="none")
ax.draw(); print(fig.report()); fig.save(FIGS + "/m44_cmd.png")

# 5) 径向密度
dens = rows(PROD + "/m44_density.csv")
r = col(dens, "r_arcmin"); s = col(dens, "sigma")
xs_, ys_ = zip(*fin(r, s))
fig = Figure(profile="nature", size="double")
ax = fig.axes(xlim=(0, 40), ylim=(0, max(ys_) * 1.12),
              xlabel="r (arcmin)", ylabel="$\\Sigma$ (arcmin$^{-2}$)")
plot_series(ax, list(xs_), list(ys_), marker="circle", ms_pt=2.5,
            lw_pt=1.0, color=BLUE, linestyle="-")
ax.draw(); print(fig.report()); fig.save(FIGS + "/m44_density.png")

print("done")
