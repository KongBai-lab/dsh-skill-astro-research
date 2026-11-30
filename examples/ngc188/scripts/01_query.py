"""NGC 188 取数：CG2020 参数/成员 + 2MASS 天区。输出 data/*.vot
运行：python3 scripts/01_query.py
坐标：NGC 188 (C 0024+853)  ICRS 11.86875, +85.255
"""
import os
import numpy as np
from astropy.coordinates import SkyCoord
from astroquery.vizier import Vizier

DATA = os.path.join(os.path.dirname(__file__), "..", "data")
os.makedirs(DATA, exist_ok=True)


def clean(tab):
    """VOTable 不支持 object dtype：逐元素字符串化。"""
    for c in list(tab.colnames):
        if tab[c].dtype == object:
            tab[c] = np.array([str(x) for x in tab[c]], dtype="U256")
    return tab


c = SkyCoord(11.86875, 85.255, unit="deg", frame="icrs")
v = Vizier(columns=["*"], row_limit=-1, vizier_server="vizier.cfa.harvard.edu")

# 1) CG2020 星团参数表
t1 = v.query_region(c, radius="0.5 deg", catalog="J/A+A/633/A99/table1")
tab1 = clean(t1["J/A+A/633/A99/table1"])
tab1.write(os.path.join(DATA, "ngc188_params.vot"), format="votable", overwrite=True)
print("params:", len(tab1), "rows")

# 2) CG2020 成员表（天区 0.5°，按 Cluster 名筛）
tm = v.query_region(c, radius="0.5 deg", catalog="J/A+A/633/A99/members")
mem = tm["J/A+A/633/A99/members"]
if "Cluster" in mem.colnames:
    mem = mem[mem["Cluster"] == "NGC_188"]
mem = clean(mem)
mem.write(os.path.join(DATA, "ngc188_members.vot"), format="votable", overwrite=True)
print("members:", len(mem), "rows")

# 3) 2MASS 点源表（60 arcmin）
tv = v.query_region(c, radius="60m", catalog="II/246/out")
t2 = clean(tv["II/246/out"])
t2.write(os.path.join(DATA, "ngc188_2mass.vot"), format="votable", overwrite=True)
print("2MASS:", len(t2), "rows")
