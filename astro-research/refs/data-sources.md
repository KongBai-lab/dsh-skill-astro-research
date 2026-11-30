# 天文数据源清单

常用天文数据库/服务速查：取数入口、访问方式、是否需要注册。

## 0. 速查：做什么 → 用哪个

| 任务 | 首选 | 备选 |
|---|---|---|
| 找星表/成员表 | VizieR | CDS X-Match |
| 天体名称/别名/坐标 | SIMBAD | Sesame（一次查三家） |
| 河外天体多波段 | NED | VizieR |
| 文献/引文/星表关联 | ADS → SciX（同一账号） | arXiv |
| 星团参数/成员（Gaia） | Gaia TAP | VizieR `J/A+A/...` |
| 图像（HST/JWST/TESS） | MAST | HLA |
| 红外（2MASS/WISE/Spitzer） | IRSA | VizieR |
| 高能（NuSTAR/XMM/Chandra/Swift/Fermi） | HEASARC | — |
| 光学光谱（SDSS/LAMOST） | SDSS / LAMOST DR | ESO archive |
| 时域（ZTF/ASAS-SN） | ZTF / ASAS-SN | MAST（TESS/Kepler） |

## 1. 文献与元数据

| 服务 | 用途 | 地址 | 注册 |
|---|---|---|---|---|
| **ADS / SciX** | 文献、引文、星表关联；ADS 已于 **2026-11-16 迁入 SciX**（Science Explorer），用 ADS 账号登录 SciX，库/通知/设置自动转移；**API 不变**，token 两站通用 | ui.adsabs.harvard.edu / scixplorer.org | 免费账号 + token |
| **arXiv** | 预印本全文 | arxiv.org | 免 |
| **ASCL** | 天文软件目录 | ascl.net | 免 |
| **CDS** | 斯特拉斯堡数据中心（VizieR/SIMBAD/Aladin 之家） | cds.u-strasbg.fr | 免 |

## 2. 星表与名称解析

| 服务 | 用途 | 地址 | 注册 |
|---|---|---|---|---|
| **VizieR** | 星表库（28100+ 目录）；中国镜像 vizier.china-vo.org（NAOC 运维） | vizier.cfa.harvard.edu（或 cfa/idia 镜像） | 免 |
| **SIMBAD** | 天体标识/别名/坐标 | simbad.u-strasbg.fr | 免 |
| **NED** | 河外星系多波段库 | ned.ipac.caltech.edu | 免 |
| **CDS X-Match** | 大星表交叉匹配 | cds.u-strasbg.fr | 免 |
| **Sesame** | 名称解析（SIMBAD/NED/VizieR 一次查） | vizier.idia.ac.za/viz-bin/Sesame（南非镜像） | 免 |
| **Aladin / Aladin Lite** | 天空图、HiPS | aladin.cds.unistra.fr | 免 |
| **WorldWide Telescope / VirtualSky** | 天空可视化 | worldwidetelescope.org / virtualsky.org | 免 |

## 3. 空间望远镜 / 高能 / 红外档案

| 服务 | 覆盖 | 地址 | 注册 |
|---|---|---|---|---|
| **MAST** | HST、JWST、TESS、Kepler/K2、Roman、IUE | archive.stsci.edu | 免 |
| **HEASARC** | NuSTAR、XMM、Chandra、Swift、Fermi 等 | heasarc.gsfc.nasa.gov | 免 |
| **IRSA** | 2MASS、WISE、Spitzer、Herschel | irsa.ipac.caltech.edu | 免 |
| **ESA Sky** | 多波段天空图 | sky.esa.int | 免 |
| **HLA** | 哈勃遗留档案 | hla.stsci.edu | 免 |
| **ESO archive** | 欧洲南天观测数据 | archive.eso.org | 下载需登录（可选） |

## 4. 巡天与项目数据

| 服务 | 用途 | 注册 |
|---|---|---|---|
| **Gaia Archive（TAP）** | Gaia DR3 主表 | 免 |
| **SDSS**（SkyServer / SAS / CasJobs） | 光学巡天 + 光谱 | SkyServer 免；CasJobs 需注册 |
| **LAMOST DR** | 国内光谱巡天；VO 接口：ConeSearch/SSA/TAP | **需注册**（数据下载） |
| **Pan-STARRS（PS1）** | 光学巡天 | 免 |
| **ZTF** | 时域巡天 | 免 |
| **ASAS-SN** | 全天天体时域 | 免 |
| **DES / DESI / Euclid / SkyMapper / CatWISE** | 巡天/数据储备（NADC 国际资源） | 免 |
| **2MASS / WISE** | 近/中红外 | 免 |
| **UCAC** | 天体测量星表（X-Match 示例） | 免 |
| **FIRST** | 射电星表（技术基础 firstdb 作业） | 免 |
| **NADC / China-VO** | 国家天文数据中心（LAMOST/FAST 等） | 部分数据/云服务需注册 |

## 5. TAP 端点（常用）

| 服务 | TAP 端点 |
|---|---|
| Gaia | `https://gea.esac.esa.int/tap-server/tap` |
| VizieR | `https://tapvizier.cds.unistra.fr/TAPVizieR/tap` |
| MAST | `https://mast.stsci.edu/vo-tap/api/v2.1/` |
| IRSA | `https://irsa.ipac.caltech.edu/TAP` |
| LAMOST | `https://www.lamost.org/dr12/v2.0/voservice/tap` |

## 6. 注册优先级（2026-11 建议）

1. **ADS → SciX（同账号）**：已搞定；ADS 迁 SciX 后账号通用，API 不变。
2. **LAMOST DR**：`lamost.org` 注册；国内光谱、星团化学/运动学用得到。
3. **SDSS CasJobs**：`casjobs.sdss.org`；只做网页查询不用注册。
4. **NADC**：`nadc.china-vo.org`；国内数据申请/云服务。
5. **ESO**：`archive.eso.org`；用 VLT/ESO 光谱时再搞。

其余全部免注册，直接网页或 TAP/API。

## 7. 注意

- 星表/服务会更新，引用时带检索日期。
- 材料没提的（ALMA、VLA、Chandra 独立档案、UKIDSS、GCVS/VSX 等）未收录。
- ADS 迁 SciX 的官方说明：<https://adsabs.github.io/adstoscix/>；SciX 账号说明：<https://adsabs.github.io/scixhelp/userpreferences-scix/scix-account-create>。
