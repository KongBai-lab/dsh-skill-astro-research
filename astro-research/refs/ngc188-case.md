# NGC 188 案例：已验证的完整流程（2026-11-30）

第一个端到端实测案例：取数 → 交叉匹配 → 成员复判（DBSCAN + GMM）→ 空间结构 → 运动学 → CMD 进阶。
项目：`examples/ngc188/`。

## 目标

NGC 188（C 0024+853），疏散星团，ICRS 11.798, +85.244；老（~6–7 Gyr）、金属丰度 ~0，与 M67 互补。

## 流程

```bash
cd astro-data/ngc188
python3 scripts/01_query.py     # VizieR 取数（cfa 镜像）
~/astro-stilts tmatch2 in1=data/ngc188_members.vot in2=data/ngc188_2mass.vot \
  matcher=sky values1='RA_ICRS DE_ICRS' values2='RAJ2000 DEJ2000' params=1 \
  join=1and2 out=data/ngc188_match.vot
python3 scripts/02_analysis.py  # 质量筛选 + CMD + DBSCAN
python3 scripts/03_members.py   # eps 扫描 + 成员输出
python3 scripts/05_structure.py # GMM + King + 质量分层 + 运动学 + 距离
python3 scripts/06_cmd_advanced.py  # LF + 双星粗判
python scripts/04_cmd_fig.py                    # sciplot 出图
```

## 数据

| 数据 | 来源 |
|---|---|
| CG2020 参数/成员 | VizieR `J/A+A/633/A99/table1` / `/members`（Cantat-Gaudin et al. 2020） |
| 2MASS | VizieR `II/246/out`（60′ 天区） |
| Gaia DR3 | VizieR `I/355/gaiadr3`（0.3°，G<19、RUWE<1.4、Plx>0） |

## 实测结果

| 指标 | 数值 |
|---|---|
| CG2020 成员 | 870 |
| 匹配 2MASS（1″） | 858，中位分离 0.104″ |
| Qflg=AAA & Cflg=000 | 565 |
| Gaia 天区源 | 2277 |
| DBSCAN（pm 平面，eps=0.2） | 候选 976（purity 0.76 / completeness 0.86） |
| **GMM（3 成分，pmRA/pmDE/Plx）** | **936 成员（purity 0.79 / completeness 0.85）** |
| King 拟合 | rc=4.0′，rt=59.7′ |
| 半质量半径 | 6.66′ = 3.61 pc |
| 质量分层（G<14 vs G>15） | r_h 6.10′ vs 6.83′，KS p=0.59（无显著，亮星仅 35 颗） |
| RV | n=28，中位 −41.7 km/s，σ=1.3 km/s |
| 动力学质量（η=10） | 1.4×10⁴ M☉；t_cross=2.75 Myr；t_relax=38 Myr |
| 视差距离 | 1.906 kpc（CG2020 1.864 kpc，差 2%） |
| CMD 双星候选（粗判） | 79 颗（14%） |
| 光度函数 | 峰在 K≈14.2–14.8 |

产物：`members_gmm.csv`、`density_profile.csv`、`summary.csv`、`lf.csv`、`cmd_advanced.csv`、`figs/ngc188_cmd.png`。

## 等时线：最终方案（已跑通）

- 8 线程下载 `MIST_v1.2_vvcrit0.4_UBVRIplus.txz`（160 MB，7.2 分钟）；
- 直接读 `.iso.cmd`（含 2MASS J/H/K），age=7.08 Gyr、[Fe/H]=0、μ=11.35；
- 产出 `figs/ngc188_cmd_iso.png`：RGB 段贴合、主序略偏蓝；
- 坑：`full_isos` 没有星等；isochrones 的 BC 表接口问题；pandas 3 不兼容 → 都记在 `refs/isochrone-mist.md`。

## 踩过的坑（都已修）

1. VizieR 显式指定镜像 → `vizier_server='vizier.cfa.harvard.edu'`；
2. 名称解析用 Sesame 或文献坐标；
3. Gaia TAP 流断 → 改用 VizieR `I/355/gaiadr3`；
4. VizieR `SimbadName` 是 object dtype → 写 VOTable 前逐元素 `str()` 转 `U256`；
5. DBSCAN 3D 标准化 eps=0.3 吞 78% 源 → 改自行平面（mas/yr）eps=0.2；
6. 纯 Python 环境没有 numpy → 出图脚本用纯 `csv`/`math`；
7. King 拟合 rt 无约束会跑出负值 → `curve_fit` 加 bounds（rc 0.1–10′，rt 3–300′）。

## 可复用的结论

- 流水线：`astroquery 取数 → STILTS 匹配 → Python 分析（DBSCAN/GMM/King/运动学）→ sciplot 出图`，已验证可跑；
- 成员判定优先 GMM（比 DBSCAN 稳），必须给 eps/成分数敏感性；
- 等时线受网络/编译限制，需先解决网格下载。
