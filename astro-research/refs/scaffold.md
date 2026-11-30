# 项目脚手架与归档（可复现）

新项目一条命令建好目录、README、环境快照、入口脚本骨架。

## 1. 建项目

```bash
PROJ=examples/<project>
mkdir -p "$PROJ"/{data,scripts,products,figs,_tmp}
cd "$PROJ"
printf 'data/     原始下载，只读\nscripts/  可复现脚本\nproducts/ 成果表\nfigs/     图\n_tmp/     中间物\n' > README.md
.venv/bin/pip freeze > environment-freeze.txt
date -u +%FT%TZ > environment-freeze.date
```

## 2. README 模板

```markdown
# <project>
## 数据来源
- 星表 A：VizieR J/A+A/618/A93（Cantat-Gaudin et al. 2018, A&A 618, A93）
- 星表 B：2MASS II/246（Skrutskie et al. 2006）
- 下载日期：YYYY-MM-DD
## 选择标准
- 条件一（如 PMemb > 0.5）
- 条件二（如匹配容差 1 arcsec、Qflg=AAA）
## 行数与列说明
- members.csv：<N> 行；列：Source, RA_ICRS, DE_ICRS, PMemb, Jmag, Hmag, Kmag
## 复现
- 入口：scripts/01_query.py → scripts/02_match.sh → scripts/03_members.py
- 环境：Python 3.11，依赖见 environment-freeze.txt
## 结果校验
- 关键数：<行数/匹配率/中位分离>；sha256 见 checksums.txt
```

## 3. 入口脚本骨架

`scripts/01_query.py`：

```python
"""从 VizieR 取成员表；输出 data/members.vot。运行：python scripts/01_query.py"""
from astroquery.vizier import Vizier

v = Vizier(columns=['Cluster', 'Source', 'RA_ICRS', 'DE_ICRS', 'PMemb'],
           column_filters={'Cluster': 'NGC_2682', 'PMemb': '>0.5'},
           row_limit=-1)
tables = v.get_catalogs('J/A+A/618/A93/members')
tables['J/A+A/618/A93/members'].write('data/members.vot', format='votable', overwrite=True)
```

`scripts/02_match.sh`：

```bash
#!/bin/sh
set -e
stilts tmatch2 in1=data/members.vot in2=data/2mass.vot matcher=sky \
  values1='RA_ICRS DE_ICRS' values2='RAJ2000 DEJ2000' params=1 \
  join=1and2 out=data/matched.vot
```

`scripts/03_members.py`：读 `data/matched.vot`，用 sklearn DBSCAN 判成员，写 `products/members_selected.csv`（带成员标签与距离）。

## 4. 结果校验（防"跑过但不知道对不对"）

```bash
find products -type f -exec sha256sum {} \; > checksums.txt
```

- 每步脚本把行数、匹配率、中位分离打印并写进 `_tmp/run.log`；
- 交付前对关键数字（行数、匹配对数、成员数）与课件/论文的参考值比对，差异写进 README。

## 5. 收尾

- 中间文件留在 `_tmp/`，`data/` 不动；
- `environment-freeze.txt` + 脚本 + README 三件套齐全才算可复现；
- 清理按 `workspace-hygiene` skill 的三色判据，不删 `data/`、`products/`、`scripts/`。
