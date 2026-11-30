---
name: astro-research
version: 0.2.0
verified: 2026-11-30
core: 0.2.3-alpha.2+dshm.1
description: 天文数据处理与研究流程：用 astroquery/pyvo/STILTS 取星表与时域数据、清洗与交叉匹配、星团成员判定、等时线与消光参数推断，产出可复现的成果表、脚本与 README。适用于星团/恒星/时域数据的批处理与论文星表复现；出图交给 scifig（sciplot），读讲义交 ohos-doc-read。
whenToUse: 用户要"处理星表/FITS/VOTable 数据""从 VizieR/SIMBAD/MAST/Gaia/HEASARC 取数""把两张表交叉匹配""挑星团成员""拟合等时线/年龄/距离/消光""算红化""用 stilts 批处理""帮我分析这批观测/光变数据"，或要复现某篇论文的星表选择与成员表。
---

# astro-research：天文数据处理与研究流程

## 0. 边界与分工

| 你要的 | 走哪里 |
|---|---|
| 取星表、清洗、交叉匹配、成员判定、参数推断、成果表 | ✅ 本 skill |
| 出版级数据图（CMD、光变、残差、多面板） | ❌ 用 `scifig`（`sciplot` 库） |
| 装饰性图表（PPT/报告里的柱/饼/流程） | ❌ 用 `diagram` |
| 读讲义 PDF/PPTX、扫描件 | ❌ 用 `ohos-doc-read` |
| 文献/公式核查 | ❌ 用 `literature-verify` |

口诀：**处理数据 + 产出成果表 → 本 skill；把数据画成投稿图 → scifig。**

看图流程：**STILTS `plot2d`/`plothist` 快查（10 秒，看数据形状）→ Python 分析 → sciplot 交付图**。快查不追求好看、不当交付物；正式图必须过 sciplot 合规检查（详见 `refs/stilts.md` §8）。

## 0.5 前置检查

- 在 DSHM 上：先调用 `openeuler_status` 工具，有 `fusion-guest` 节点才继续；无节点先启动融合开发引擎。
- 在普通 Linux/macOS：确认 `python3 -c "import astropy"` 与 `command -v stilts` 都成功；否则先按 §1 安装。
- 宿主只负责 sciplot 出图与共享目录读写；取数、STILTS、光变、等时线都在分析环境执行。

## 1. 环境要求（实测于 Linux / Python 3.11）

| 项 | 建议 |
|---|---|
| 系统 | Linux（实测 openEuler 24.03 aarch64 融合引擎 + HarmonyOS 宿主；其他发行版同理） |
| Python | 3.11（3.10+ 可用） |
| 核心包 | astropy、astroquery、pyvo、pandas、scikit-learn、emcee、corner、dustmaps、sep、healpy、arxiv、lightkurve、photutils |
| STILTS | 下载 jar + JDK 21，放进 PATH |
| pip | 中国大陆可用 `-i https://pypi.tuna.tsinghua.edu.cn/simple` |
| 编译 | 装 `python3-devel` 后可编译 photutils、gdspy 等源码包 |
| 数据源 | 推荐端点见 `refs/mirrors.md` |

**数据目录约定**：项目根 `examples/<project>/`（或任意工作目录），出图脚本读同一目录。

项目内固定结构：`data/`（原始下载，只读）、`scripts/`（可复现脚本）、`products/`（成果表）、`figs/`（图）、`_tmp/`（中间物）、`README.md`。

## 2. 取数

### 2.1 VizieR 论文星表（astroquery）

```python
from astroquery.vizier import Vizier
v = Vizier(columns=['Cluster','Source','RA_ICRS','DE_ICRS','PMemb'],
           column_filters={'Cluster':'NGC_2682','PMemb':'>0.5'},
           row_limit=-1, vizier_server='vizier.cfa.harvard.edu')
tables = v.get_catalogs('J/A+A/618/A93/members')
members = tables['J/A+A/618/A93/members']
print(len(members), members.colnames)
```

- `columns='*'` 取全部；`row_limit=-1` 不限行（默认 50 行，**最容易踩的坑**）；
- 表键名从 `Vizier.get_catalogs('J/A+A/618/A93')` 返回的 keys 里查，不要猜子表路径。
- 建议显式指定镜像：`vizier_server='vizier.cfa.harvard.edu'`（或 `vizier.idia.ac.za`）。

### 2.2 SIMBAD

```python
from astroquery.simbad import Simbad
obj = Simbad.query_object('M 67')          # 主标识 + ICRS 坐标
ids = Simbad.query_objectids('Polaris')    # 所有别名
```

名称解析也可用 Sesame（`vizier.idia.ac.za/viz-bin/Sesame`），一次查 SIMBAD/NED/VizieR。

### 2.3 MAST / TESS 光变

```python
from astroquery.mast import Observations
obs = Observations.query_criteria(obs_collection='TESS', target_name='261136679',
                                  provenance_name='SPOC', dataproduct_type='timeseries')
prods = Observations.get_product_list(obs)
lc = Observations.filter_products(prods, productSubGroupDescription='LC',
                                  extension='fits')
# 下载：Observations.download_products(lc, download_dir='data/')
```

TESS 列定义：`TIME` 是 BTJD（BJD − 2457000），`PDCSAP_FLUX` 已归一化，`PDCSAP_FLUX_ERR` 是误差；不要当 BJD 用。

### 2.4 HEASARC（X 射线观测记录）

```python
from astroquery.heasarc import Heasarc
rec = Heasarc.query_region('Cyg X-1', mission='numaster', radius='10m')
```

### 2.5 pyvo：Gaia TAP / ADQL（大表首选）

```python
import pyvo
svc = pyvo.dal.TAPService('https://gea.esac.esa.int/tap-server/tap')
adql = """
SELECT source_id, ra, dec, parallax, pmra, pmdec, phot_g_mean_mag,
       bp_rp, ruwe, astrometric_excess_noise
FROM gaiadr3.gaia_source
WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 132.8479, 11.8150, 0.5))
  AND parallax > 0.2 AND ruwe < 1.4
"""
tab = svc.search(adql, maxrec=200000).to_table()
```

- 大查询用 `launch_job_async` + 轮询，避免同步超时：
  ```python
  job = svc.submit_job(adql, maxrec=2000000)
  job.run().wait(); tab = job.fetch_result().to_table()
  ```
- 先 `SELECT TOP 10` 验证列名与坐标范围，再放大。
- 天区级查询也可以直接用 VizieR `I/355/gaiadr3`（见 `refs/mirrors.md`），省去 TAP 作业管理。

## 3. 清洗与交叉匹配（STILTS，命令行最快）

STILTS 已装：`stilts <task> args`。常用任务：

```bash
# 格式转换：VOTable → ECSV/CSV/FITS
stilts tcopy in=members.vot out=members.ecsv ofmt=ecsv

# 过滤与派生列
stilts tpipe in=members.vot out=sel.vot cmd='select PMemb > 0.5'

# 交叉匹配（推荐 tmatch2：支持 sky + 任意列组合）
stilts tmatch2 in1=members.vot in2=2mass.vot matcher=sky \
  values1='RA_ICRS DE_ICRS' values2='RAJ2000 DEJ2000' \
  params=1 join=1and2 out=match.vot

# 只按位置匹配（等价简写）
stilts tskymatch2 in1=a.vot in2=b.vot \
  ra1=RA_ICRS dec1=DE_ICRS ra2=RAJ2000 dec2=DEJ2000 \
  error=1 join=1and2 out=match.vot

# 统计 / 排序 / 合并
stilts tstat in=match.vot cmd='stats PMemb'
stilts tsort in=match.vot out=sorted.vot key=Gmag
stilts tcat in='a.vot b.vot' out=merged.vot
```

- `params=1` 是匹配容差（arcsec）；`join=1and2|1or2|all1|all2|1not2` 控制保留哪些行；
- 参数带空格的值用**单引号**包住；整个命令在 shell 里不要再套双引号；
- 匹配结果里的 `Separation` 列可用来写"容差 vs 匹配数"的检查（如 1″ 得 684 对、0.5″ 得 681 对）；
- 大表（>10^6 行）先用 `tpipe cmd='select ...'` 缩列再匹配，STILTS 默认堆内存有限。
- 完整任务表、参数含义与坑（join/find/fixcols/引号/内存）见 `astro-research/refs/stilts.md`；省时间用法见其 §7（先 `omode=stats`、先缩列、字符串筛选放 Python）。

## 4. 星团成员判定

### 4.1 DBSCAN（已装，够用）

```python
import numpy as np
from sklearn.cluster import DBSCAN

X = np.column_stack([np.asarray(t['pmra'], float),
                     np.asarray(t['pmdec'], float),
                     np.asarray(t['parallax'], float)])
ok = np.all(np.isfinite(X), axis=1)
Xs = (X[ok] - np.median(X[ok], 0)) / np.std(X[ok], 0)   # 三轴等权标准化
labels = DBSCAN(eps=0.3, min_samples=20).fit_predict(Xs)
```

- 星团成员是"自行+视差空间里最密的那团"，`eps=0.2~0.5`、`min_samples=10~50` 按场星密度调；
- ⚠️ **别在 3D 标准化空间用 eps=0.3**：NGC 188 实测会把 78% 源吞进一个簇（purity 0.42）；改在自行平面（mas/yr）用 eps=0.2，purity 0.76。eps 从 0.2→0.8 purity 0.76→0.48，必须给敏感性表。
- 必做检查：视差零点（Gaia 全局约 −17 μas）、双星/RUWE>1.4 剔除、与文献成员表（Cantat-Gaudin、Hunt & Reffert）比对重叠率；
- 结果表保留成员概率/距离，不要只留 0/1 标签。

### 4.2 GMM（推荐，比 DBSCAN 稳）

三维高斯混合（pmRA/pmDE/Plx），自动区分星团+场星成分。NGC 188 实测 3 成分（星团权重 0.41），purity 0.79 / completeness 0.85（DBSCAN 为 0.76 / 0.86）。

```python
from sklearn.mixture import GaussianMixture
X = np.column_stack([pmra, pmdec, plx])          # 物理单位即可
gmm = GaussianMixture(n_components=3, covariance_type='full',
                      random_state=42, n_init=5).fit(X)
centers = gmm.means_
comp = np.argmin((centers[:, 0]-pm0)**2 + (centers[:, 1]-pm1)**2)  # 星团成分
prob = gmm.predict_proba(X)[:, comp]             # 成员概率
```

- 成分数 2–3 都试，报告各成分均值/权重；
- 与文献成员表比对 purity/completeness，别只看簇大小。

### 4.3 pyUPMASK（可选，未装）

`pyupmask` 的 GMM+DBSCAN 组合判据是星团文献常用法；装法：
`.venv/bin/pip install -i https://pypi.tuna.tsinghua.edu.cn/simple pyupmask`
（纯 Python，装完即可用；API 以官方 README 为准。）

## 5. 参数推断

### 5.1 消光/红化（已装 dustmaps）

```python
from astropy.coordinates import SkyCoord
from dustmaps.sfd import SFDQuery
q = SFDQuery()                       # 首次调用会下载地图（约几百 MB，确认网络与磁盘）
ebv = q(SkyCoord(ra, dec, unit='deg', frame='icrs'))
```

- SFD 是全天二维图；星团距离远时注意"积分到距离"的 3D 图（Green19/Leike）与 `mwdust`；
- 红化系数按波段用 `R_V` 与 `A_λ/E(B−V)` 换算，写出采用值。

### 5.2 等时线拟合（未装，按需）

`isochrones` + `SPInS`（贝叶斯联合拟合 age/distance/[Fe/H]/Av）：

```bash
.venv/bin/pip install -i https://pypi.tuna.tsinghua.edu.cn/simple isochrones spins
```

```python
from isochrones import get_ichrone
iso = get_ichrone('mist', bands=['G','BP','RP'])   # 首次下载 MIST 网格，约 2 GB
```

- 网格下载前先确认磁盘；MIST/BaSTI/Dartmouth/PARSEC 的 `bands` 名不同，先查文档；
- 拟合结果必须给 χ²/似然、先验、样本数与收敛诊断，图交 scifig。

### 5.3 自写模型

`emcee` + `corner` 已装：自定义似然（距离模数、红化、成员概率）时直接写，后验图走 scifig。

## 6. 出图与交付

- **图**：交 `scifig`（`sciplot` 用 Python 运行）。数据与脚本放同一项目目录，出图脚本读 `products/`。
- **表**：成果表统一 VOTable 或 ECSV（保留列名与单位）；FITS 只用于图像/光谱/时域原始产品。
- **README 模板**（每个项目必写）：

```markdown
# <project>
## 数据来源
- 星表 A：VizieR J/A+A/618/A93（Cantat-Gaudin et al. 2018, A&A 618, A93）
- 星表 B：2MASS II/246（Skrutskie et al. 2006）
- 下载日期：YYYY-MM-DD
## 选择标准
- PMemb > 0.5；匹配容差 1 arcsec；Qflg=AAA 且 Cflg=000
## 行数与列说明
- members.csv：<N> 行；列：Source, RA_ICRS, DE_ICRS, PMemb, Jmag, Hmag, Kmag
## 复现
- 入口：scripts/01_query.py, 02_match.sh, 03_members.py
- 环境：Python 3.11，STILTS 命令见 scripts/02_match.sh
```

## 7. 坑与禁令

1. **Python 版本**：统一 3.11（numba、photutils 等对 3.14 支持不全）。
2. **photutils 需编译**：先装 `python3-devel`，否则 `Python.h` 缺失。
3. **galpy / astro-gala**：需要编译（gsl/fftw/hdf5），或用 conda-forge。
4. **数据与脚本放同一项目目录**：便于复现与出图。
5. **VizieR 默认只回 50 行**：`row_limit=-1` 必加。
6. **Gaia 大查询**：用 async job + `maxrec` 分块，避免同步超时。
7. **TESS 时间/流量**：`TIME` 是 BTJD，`PDCSAP_FLUX` 已归一化。
8. **STILTS 引号**：含空格的参数必须单引号，shell 里不要套双引号。
9. **VizieR 显式指定镜像**：`vizier_server='vizier.cfa.harvard.edu'` 或 `vizier.idia.ac.za`。
10. **VizieR object 列**：写 VOTable 前逐元素 `str()` 转 `U256`。
11. **DBSCAN eps 陷阱**：3D 标准化 eps=0.3 会吞掉大部分源；改自行平面（mas/yr）eps=0.2，并给敏感性表。
12. **纯 Python 环境无 numpy**：读 CSV 用 `csv` + `math` 纯列表。
13. **等时线：先下 UBVRIplus 包**（160 MB，带 2MASS J/H/K），直接读 `.iso.cmd`；`full_isos` 只有恒星参数、没有星等。
14. **isochrones × pandas 3**：`delim_whitespace` 已移除、`to_hdf` 位置参数报错、`tarfile.open` 需 `r:xz`（见 `refs/isochrone-mist.md` §3）。
15. **isochrones 报 BC 错误**：直接用 UBVRIplus 包读表，绕开 BC 网格。
16. **等时线画图按 `initial_mass` 排序**：按 K 排序会连成乱线；x=J−K、y=K、星等轴反向。
17. **大文件多线程下载**：`astro-research/scripts/download_mist.py <url>`。
18. **TESS 光变**：若 MAST 的 astroquery 超时，用 `lightkurve.search_lightcurve`；W UMa 周期图常给半周期；`fold(normalize_phase=True)`。

## 8. 交付前验收

- [ ] 数据来源可追溯（URL / bibcode / 下载日期写进 README）
- [ ] 选择标准 + 行数可复现（脚本入口 + 随机种子；STILTS 参数写进脚本）
- [ ] 成果表列名/单位规范（VO 约定：`_RAJ2000`、`_DEJ2000`、单位放 `unit`）
- [ ] 图由 scifig 产出并过其合规检查
- [ ] 中间产物在 `_tmp/`，`data/` 只读不改
- [ ] README 齐全（§6 模板）

## 10. 调研与文献（扩展，refs/）

触发：要"摸清一个星团/天区做过什么""找相关论文""查论文用了什么星表"时。

| 任务 | 读 |
|---|---|
| 目标/星表调研：别名、星团参数目录、Gaia 覆盖、MAST/HEASARC 观测、关键文献，输出 `dossier.md` | `astro-research/refs/target-dossier.md` |
| 文献检索与追踪：arXiv、SIMBAD、ADS（可选 token）、Semantic Scholar、OpenAlex、Crossref、论文↔星表关联 | `astro-research/refs/literature.md` |
| 新项目脚手架与归档：目录、README、环境快照、入口脚本、结果校验 | `astro-research/refs/scaffold.md` |
| 数据源清单与注册状态：常用库、TAP 端点、注册优先级、选库指南 | `astro-research/refs/data-sources.md` |
| 服务端点与镜像：推荐端点、取数入口与使用要点 | `astro-research/refs/mirrors.md` |
| NGC 188 案例：已验证的完整流程（取数→匹配→成员→CMD→出图） | `astro-research/refs/ngc188-case.md` |
| STILTS 操作速查：任务表、tmatch2/tskymatch2/tpipe 参数、join/find/引号坑 | `astro-research/refs/stilts.md` |
| MIST 等时线：三件套、缓存路径、pandas3 补丁、直接读 UBVRIplus | `astro-research/refs/isochrone-mist.md` |
| TESS 光变：lightkurve、周期图半周期陷阱、相位折叠、FFI cutout | `astro-research/refs/tess-lightcurve.md` |

- 分工：本 skill 负责"找和追"；DOI/公式/引文真实性核查 → `literature-verify`。
- ADS 现状（2026-11 官方口径）：免费注册 + 免费 API token；官方 **5000 请求/天**（按 endpoint 限速、UTC 午夜重置，响应头 `X-RateLimit-*` 为准）；全文受出版商版权限制；禁止批量爬取与再分发。有 token 用 `ads` 包，没有就用 arXiv + SIMBAD + Semantic Scholar。
- 依赖：`arxiv` 4.1.0 已装；`ads`（客户端）拿到 ADS token 后再装；其余用已装的 astroquery/pyvo。
