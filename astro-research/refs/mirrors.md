# 数据源端点（推荐清单）

> 以下都是公开、无需注册的常用接口。可用性随网络环境变化，使用前建议先做一次小查询验证。

## 取数入口

| 要什么 | 推荐端点 | 说明 |
|---|---|---|
| 星表、成员表、星团参数 | VizieR：`vizier.cfa.harvard.edu` 或 `vizier.idia.ac.za`（南非镜像） | 服务端过滤，0.5° 查询秒级 |
| Gaia DR3 天区 | VizieR `I/355/gaiadr3` | 列名 `Source/Plx/pmRA/pmDE`，比直接 TAP 省事 |
| 图像 / 时域（HST、TESS、Kepler） | MAST `mast.stsci.edu` | `lightkurve` 直连 |
| 红外（2MASS、WISE、Spitzer） | IRSA `irsa.ipac.caltech.edu` | |
| 高能（NuSTAR、XMM、Swift 等） | HEASARC `heasarc.gsfc.nasa.gov` | |
| 文献 | arXiv `export.arxiv.org`、OpenAlex `api.openalex.org`、Crossref `api.crossref.org` | 均免费、无需 token |
| 名称解析 | Sesame：`vizier.idia.ac.za/viz-bin/Sesame` | 一次查 SIMBAD/NED/VizieR |
| 星表交叉 | CDS X-Match（经 VizieR 镜像） | 大表匹配用 |

## 镜像与加速

- VizieR 有多国镜像（cfa、idia 等），优先就近选择；
- PyPI 在中国大陆可用 `https://pypi.tuna.tsinghua.edu.cn/simple`；
- 大文件（如 MIST 等时线网格）建议多线程下载，见 `astro-research/scripts/download_mist.py`。

## 使用要点

```python
from astroquery.vizier import Vizier
v = Vizier(columns=["*"], row_limit=-1,
           vizier_server="vizier.cfa.harvard.edu")   # 显式指定镜像
```

- Gaia 天区查询用 VizieR `I/355/gaiadr3`，列名是 VizieR 风格；
- 名称/坐标优先用 Sesame 或文献值；
- TESS 光变用 `lightkurve.search_lightcurve`（走 MAST）；
- 切换网络后，先跑一次小查询验证端点可用性。
