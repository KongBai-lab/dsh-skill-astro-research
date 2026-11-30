"""NGC 188 CMD 出图（sciplot / scifig）：J-Ks vs Ks，质量筛选样本 565 颗。
运行：python 工具 file 模式（纯 Python，无 numpy，用纯列表）。
"""
import csv
import math
import sys

sys.path.insert(0, "sciplot-tools")
for m in list(sys.modules):
    if m == "sciplot" or m == "raster" or m.startswith("sci"):
        sys.modules.pop(m, None)

from sciplot import Figure, plot_series

CSV = "os.path.dirname(os.path.dirname(os.path.abspath(__file__)))/products/ngc188_cmd.csv"
OUT = "os.path.dirname(os.path.dirname(os.path.abspath(__file__)))/figs/ngc188_cmd.png"

rows = list(csv.DictReader(open(CSV)))
xs, ys = [], []
for r in rows:
    try:
        a, b = float(r["J_K"]), float(r["Kmag"])
    except (TypeError, ValueError):
        continue
    if math.isfinite(a) and math.isfinite(b):
        xs.append(a)
        ys.append(b)

fig = Figure(profile="nature", size="single")
ax = fig.axes(xlim=(0.25, 1.35), ylim=(7.0, 15.5), invert_y=True,
              xlabel="J $-$ K$_s$ (mag)", ylabel="K$_s$ (mag)")
plot_series(ax, xs, ys, marker="circle", color="#0072B2", linestyle="none")
ax.draw()
print(fig.report())
fig.save(OUT)
print("saved", OUT, "n=", len(xs))
