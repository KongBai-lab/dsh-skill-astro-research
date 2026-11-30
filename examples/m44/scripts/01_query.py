"""M44 (Praesepe, NGC 2632) 取数：CG2020 参数/成员 + 2MASS + Gaia DR3。
坐标：ICRS 130.100, +19.667（M44 核心）
运行：python3 scripts/01_query.py
"""
import os
import numpy as np
from astropy.coordinates import SkyCoord
from astroquery.vizier import Vizier

DATA = os.path.join(os.path.dirname(__file__), "..", "data")
os.makedirs(DATA, exist_ok=True)


def clean(tab):
    for c in list(tab.colnames):
        if tab[c].dtype == object:
            tab[c] = np.array([str(x) for x in tab[c]], dtype="U256")
    return tab


c = SkyCoord(130.100, 19.667, unit="deg", frame="icrs")
v = Vizier(columns=["*"], row_limit=-1, vizier_server="vizier.cfa.harvard.edu")

# 1) 参数表
t1 = v.query_region(c, radius="0.8 deg", catalog="J/A+A/633/A99/table1")
tab1 = clean(t1["J/A+A/633/A99/table1"])
tab1.write(os.path.join(DATA, "m44_params.vot"), format="votable", overwrite=True)
print("params:", len(tab1), [r["Cluster"] for r in tab1])

# 2) 成员表
tm = v.query_region(c, radius="0.8 deg", catalog="J/A+A/633/A99/members")
mem = tm["J/A+A/633/A99/members"]
if "Cluster" in mem.colnames:
    mem = mem[mem["Cluster"] == "NGC_2632"]
mem = clean(mem)
mem.write(os.path.join(DATA, "m44_members.vot"), format="votable", overwrite=True)
print("members:", len(mem))

# 3) 2MASS（60'，注意亮星饱和）
tv = v.query_region(c, radius="60m", catalog="II/246/out")
t2 = clean(tv["II/246/out"])
t2.write(os.path.join(DATA, "m44_2mass.vot"), format="votable", overwrite=True)
print("2MASS:", len(t2))

# 4) Gaia DR3（0.6°）
vg = Vizier(columns=["Source", "RA_ICRS", "DE_ICRS", "Plx", "pmRA", "pmDE", "Gmag", "BP-RP", "RUWE"],
            column_filters={"Gmag": "<19", "RUWE": "<1.4", "Plx": ">0"},
            row_limit=-1, vizier_server="vizier.cfa.harvard.edu")
tg = vg.query_region(c, radius="1.2 deg", catalog="I/355/gaiadr3")
g = clean(tg["I/355/gaiadr3"])
g.write(os.path.join(DATA, "m44_gaia.vot"), format="votable", overwrite=True)
print("Gaia:", len(g))
