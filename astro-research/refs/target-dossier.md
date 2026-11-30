# 目标/星表调研（target dossier）

给一个星团名或坐标，产出"这个目标做过什么、能用什么数据"的一页调研表。
工具全部已装（astroquery / pyvo），arXiv 需要 `pip install arxiv`（纯 Python）。

## 流程（6 步，每步都可单独跑）

### 1. 解析目标：别名 + 坐标

```python
from astroquery.simbad import Simbad
obj = Simbad.query_object('M 67')            # main_id, ra, dec, otype, V, parallax…
ids = Simbad.query_objectids('M 67')         # 全部别名（NGC/ESO/…）
print(obj['main_id', 'ra', 'dec', 'otype'])
print(ids)
```

坐标统一转 ICRS 度：`from astropy.coordinates import SkyCoord; c = SkyCoord(obj['ra'], obj['dec'], unit=('hourangle','deg'))`，或直接用 SIMBAD 返回的 ICRS 十进制值。

### 2. 星团参数目录（VizieR）

不背目录号，按关键词检索，再用返回的 key 取表：

```python
from astroquery.vizier import Vizier
cats = Vizier.find_catalogs(['open cluster', 'cluster catalogue'])
for k, v in cats.items():
    print(k, '|', v)          # k 形如 'J/A+A/633/A99'
```

常用目录（存在性已确认，**表键以 find_catalogs 返回为准**）：
- `J/A+A/633/A99` —— Cantat-Gaudin et al. 2020：Gaia 星团参数汇总（成员星、距离、年龄、金属丰度）
- `J/A+A/618/A93` —— Cantat-Gaudin et al. 2018：成员星表（单星 PMemb）
- Kharchenko et al. 2013（MWSC）、Dias et al. 2021（DAML 更新）、Hunt & Reffert 2023/2024（Gaia 星团普查）

取某星团的一行：

```python
v = Vizier(columns=['Cluster','RA_ICRS','DE_ICRS','plx','dmode','Age','[Fe/H]'],
           column_filters={'Cluster': 'NGC_2682'}, row_limit=-1)
t = v.get_catalogs('J/A+A/633/A99')
```

### 3. Gaia 覆盖量（TAP）

```python
import pyvo
svc = pyvo.dal.TAPService('https://gea.esac.esa.int/tap-server/tap')
q = ("SELECT COUNT(*) AS n FROM gaiadr3.gaia_source "
     "WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',132.8479,11.8150,0.5))")
print(svc.search(q).to_table())
```

### 4. 已有观测：MAST / HEASARC

```python
from astroquery.mast import Observations
obs = Observations.query_criteria(obs_collection='TESS', s_ra=132.8479, s_dec=11.8150, radius=0.5)
print(len(obs), set(obs['provenance_name']))

from astroquery.heasarc import Heasarc
x = Heasarc.query_region('M 67', mission='numaster', radius='10m')
```

### 5. 文献：arXiv + SIMBAD bibcode

```python
import arxiv
s = arxiv.Search(query='all:"M 67" OR all:"NGC 2682"', max_results=20,
                 sort_by=arxiv.SortCriterion.SubmittedDate)
for r in arxiv.Client().results(s):
    print(r.published.date(), r.title, r.entry_id)
```

反向（论文 → 它研究的天体）：`Simbad.query_bibcode('2018A&A...618A..93C')`。

### 6. 输出 `dossier.md`

```markdown
# <target> 调研（YYYY-MM-DD）
## 基本
- 主标识 / 别名：
- ICRS 坐标：
- 类型：
## 星团参数（文献）
| 来源 | 距离(pc) | 年龄(log t) | [Fe/H] | N_members |
|---|---|---|---|---|
## 数据覆盖
- Gaia DR3 天区源数：
- TESS / Kepler 观测：
- X 射线（HEASARC）：
## 关键文献（近 5 年）
- bibcode | 标题 | 年份
## 结论与缺口
- 已有什么、缺什么（如缺光谱/缺高精度自行）
```

## 注意

- `Vizier.find_catalogs` 一次别塞太多关键词，返回慢且杂；先 2–3 个词。
- 所有行数/参数写进 dossier 并注明**检索日期**，星表会更新。
- 查不到就当"缺口"写进结论，不要编。
