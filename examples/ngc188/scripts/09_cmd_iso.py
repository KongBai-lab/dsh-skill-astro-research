"""NGC 188 CMD + MIST 等时线叠加（sciplot）。纯 Python 跑。
输入：products/ngc188_cmd.csv、products/ngc188_mist_iso.csv
输出：figs/ngc188_cmd_iso.png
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


def col(rs, name):
    out = []
    for r in rs:
        try:
            out.append(float(r[name]))
        except (KeyError, ValueError):
            out.append(float("nan"))
    return out


cmd = rows(PROD + "/ngc188_cmd.csv")
x = [v for v in col(cmd, "J_K") if math.isfinite(v)]
y = [v for v in col(cmd, "Kmag") if math.isfinite(v)]
x, y = zip(*[(a, b) for a, b in zip(x, y) if math.isfinite(a) and math.isfinite(b)])

iso = rows(PROD + "/ngc188_mist_iso.csv")
ix = col(iso, "J_K")
iy = col(iso, "Kmag")
im = col(iso, "mass")
pts = [(a, b, m) for a, b, m in zip(ix, iy, im) if math.isfinite(a) and math.isfinite(b) and math.isfinite(m)]
pts.sort(key=lambda t: t[2])          # 按质量排序，连成等时线
ix = [p[0] for p in pts]
iy = [p[1] for p in pts]

fig = Figure(profile="nature", size="single")
ax = fig.axes(xlim=(0.25, 1.35), ylim=(7.0, 15.5), invert_y=True,
              xlabel="J $-$ K$_s$ (mag)", ylabel="K$_s$ (mag)")
plot_series(ax, x, y, marker="circle", color="#0072B2", linestyle="none")
plot_model(ax, ix, iy, color="#D55E00", linestyle="--")
ax.legend([{"kind": "marker", "color": "#0072B2", "label": "NGC 188 members", "marker": "circle"},
           {"kind": "line", "color": "#D55E00", "label": "MIST 7 Gyr, [Fe/H]=0, d=1.86 kpc", "dash": (5, 3)}],
          loc="lower right")
ax.draw()
print(fig.report())
fig.save(FIGS + "/ngc188_cmd_iso.png")
print("saved", FIGS + "/ngc188_cmd_iso.png", "n=", len(x), "iso points=", len(ix))
