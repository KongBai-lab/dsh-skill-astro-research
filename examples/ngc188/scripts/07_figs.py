"""NGC 188 全部可做图（sciplot / scifig）。纯 Python 跑（无 numpy，纯列表）。
输入：products/*.csv；输出：figs/*.png。
"""
import csv
import math
import os
import sys

sys.path.insert(0, "sciplot-tools")
for m in list(sys.modules):
    if m == "sciplot" or m == "raster" or m.startswith("sci"):
        sys.modules.pop(m, None)

from sciplot import Figure, plot_series, plot_model

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROD = BASE + "/products"
FIGS = BASE + "/figs"


def rows(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def col(rs, name, float_=True):
    out = []
    for r in rs:
        v = r.get(name, "")
        try:
            out.append(float(v) if float_ else str(v))
        except (TypeError, ValueError):
            out.append(float("nan") if float_ else "")
    return out


def finite(x, y):
    xs, ys = [], []
    for a, b in zip(x, y):
        if isinstance(a, float) and isinstance(b, float) and math.isfinite(a) and math.isfinite(b):
            xs.append(a); ys.append(b)
    return xs, ys


reg = rows(PROD + "/ngc188_members_gmm.csv")
mem = [r for r in reg if r.get("member_gmm") == "1"]
fld = [r for r in reg if r.get("member_gmm") != "1"]
print("members", len(mem), "field", len(fld))

BLUE, GRAY, RED, GREEN = "#0072B2", "#BBBBBB", "#D55E00", "#009E73"

# ---- 1) 空间分布 ----
fig = Figure(profile="nature", size="single")
ax = fig.axes(xlim=(86.0, 89.5), ylim=(84.55, 85.9),
              xlabel="R.A. (deg)", ylabel="Decl. (deg)")
plot_series(ax, col(fld, "RA_ICRS"), col(fld, "DE_ICRS"), marker="cross", color=GRAY, linestyle="none")
plot_series(ax, col(mem, "RA_ICRS"), col(mem, "DE_ICRS"), marker="circle", color=BLUE, linestyle="none")
ax.legend([{"kind": "marker", "color": GRAY, "label": "Field", "marker": "cross"},
           {"kind": "marker", "color": BLUE, "label": "GMM member", "marker": "circle"}], loc="upper right")
ax.draw(); print(fig.report()); fig.save(FIGS + "/ngc188_sky.png")

# ---- 2) 自行平面 ----
fig = Figure(profile="nature", size="single")
ax = fig.axes(xlim=(-8, 6), ylim=(-6, 6), xlabel="$\\mu_\\alpha$ (mas yr$^{-1}$)", ylabel="$\\mu_\\delta$ (mas yr$^{-1}$)")
plot_series(ax, col(fld, "pmRA"), col(fld, "pmDE"), marker="cross", color=GRAY, linestyle="none")
plot_series(ax, col(mem, "pmRA"), col(mem, "pmDE"), marker="circle", color=BLUE, linestyle="none")
ax.legend([{"kind": "marker", "color": GRAY, "label": "Field", "marker": "cross"},
           {"kind": "marker", "color": BLUE, "label": "GMM member", "marker": "circle"}], loc="upper right")
ax.draw(); print(fig.report()); fig.save(FIGS + "/ngc188_pm.png")

# ---- 3) 视差分布（阶梯线） ----
def hist(vals, edges):
    xs, ys = [], []
    for i in range(len(edges) - 1):
        n = sum(1 for v in vals if isinstance(v, float) and math.isfinite(v) and edges[i] <= v < edges[i + 1])
        xs.append(0.5 * (edges[i] + edges[i + 1])); ys.append(n)
    return xs, ys

edges = [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.2, 1.5, 2.0]
fig = Figure(profile="nature", size="single")
ax = fig.axes(xlim=(0, 1.6), ylim=(0, 260), xlabel="Parallax (mas)", ylabel="N")
xm, ym = hist(col(mem, "Plx"), edges); xf, yf = hist(col(fld, "Plx"), edges)
plot_series(ax, xm, ym, marker="none", color=BLUE, linestyle="-", label="Member")
plot_series(ax, xf, yf, marker="none", color=GRAY, linestyle="--", label="Field")
ax.legend([{"kind": "line", "color": BLUE, "label": "Member", "dash": None},
           {"kind": "line", "color": GRAY, "label": "Field", "dash": (5, 3)}], loc="upper right")
ax.draw(); print(fig.report()); fig.save(FIGS + "/ngc188_parallax.png")

# ---- 4) 径向密度 + King ----
dens = rows(PROD + "/ngc188_density_profile.csv")
r = col(dens, "r_arcmin"); sig = col(dens, "sigma_arcmin2")
xs, ys = finite(r, sig)
fig = Figure(profile="nature", size="single")
ax = fig.axes(xlim=(0, 30), ylim=(0, 40), xlabel="r (arcmin)", ylabel="$\\Sigma$ (arcmin$^{-2}$)")
plot_series(ax, xs, ys, marker="circle", color=BLUE, linestyle="none")
# King 模型（参数来自 summary：rc=4.01, rt=59.68，A 从点估计）
rc, rt = 4.01, 59.68
shape = lambda x: (1 / math.sqrt(1 + (x / rc) ** 2) - 1 / math.sqrt(1 + (rt / rc) ** 2)) ** 2
A = sum(y * shape(x) for x, y in zip(xs, ys)) / sum(shape(x) ** 2 for x in xs)
king_x = [i * 0.5 for i in range(61)]
king_y = [A * (1 / math.sqrt(1 + (x / rc) ** 2) - 1 / math.sqrt(1 + (rt / rc) ** 2)) ** 2 for x in king_x]
plot_model(ax, king_x, king_y, color=RED, linestyle="--")
ax.legend([{"kind": "marker", "color": BLUE, "label": "Data", "marker": "circle"},
           {"kind": "line", "color": RED, "label": "King (rc=4.0', rt=59.7')", "dash": (5, 3)}], loc="upper right")
ax.draw(); print(fig.report()); fig.save(FIGS + "/ngc188_density_king.png")

# ---- 5) 质量分层：亮/暗星径向累计分布 ----
def cdf(vals):
    v = sorted(x for x in vals if isinstance(x, float) and math.isfinite(x))
    n = len(v)
    return v, [i / n for i in range(1, n + 1)]

mem_r = []
for rr in mem:
    ra = float(rr["RA_ICRS"]); de = float(rr["DE_ICRS"])
    dr = (ra - 11.798) * math.cos(math.radians(85.244)); dd = de - 85.244
    mem_r.append(math.hypot(dr, dd) * 60.0)
g = col(mem, "Gmag")
bright = [x for x, gg in zip(mem_r, g) if math.isfinite(gg) and gg < 14]
faint = [x for x, gg in zip(mem_r, g) if math.isfinite(gg) and gg > 15]
fig = Figure(profile="nature", size="single")
ax = fig.axes(xlim=(0, 25), ylim=(0, 1.05), xlabel="r (arcmin)", ylabel="Cumulative fraction")
xb, yb = cdf(bright); xf, yf = cdf(faint)
plot_series(ax, xb, yb, marker="none", color=RED, linestyle="-", label="G < 14")
plot_series(ax, xf, yf, marker="none", color=BLUE, linestyle="--", label="G > 15")
ax.legend([{"kind": "line", "color": RED, "label": "G < 14", "dash": None},
           {"kind": "line", "color": BLUE, "label": "G > 15", "dash": (5, 3)}], loc="lower right")
ax.draw(); print(fig.report()); fig.save(FIGS + "/ngc188_mass_seg.png")

# ---- 6) 光度函数 ----
lf = rows(PROD + "/ngc188_lf.csv")
k = col(lf, "K_center"); n = col(lf, "N")
fig = Figure(profile="nature", size="single")
ax = fig.axes(xlim=(7, 15.5), ylim=(0, 170), xlabel="K$_s$ (mag)", ylabel="N")
plot_series(ax, k, n, marker="circle", color=GREEN, linestyle="-")
ax.draw(); print(fig.report()); fig.save(FIGS + "/ngc188_lf.png")

print("done: figures ->", FIGS)
