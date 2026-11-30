# astro-research

> 天文数据处理与研究流程：星表/时域取数 → 清洗与交叉匹配 → 星团成员判定 → 空间结构/运动学 → CMD 与等时线 → TESS 光变。
> 一套可复用的命令配方、脚本模板与踩坑记录，配套两个完整案例（NGC 188、M44）。

## English summary

A reusable workflow and command cookbook for astronomical data analysis: catalog / time-domain
data retrieval, cross-matching, open-cluster membership, spatial structure and kinematics,
CMD / isochrone fitting, and TESS light curves. Built as a **DSHM (DeepSeek Harness) skill**,
tested on a **Huawei HarmonyOS PC**: the DSHM host (HarmonyOS) runs the skill and host-side
plotting, while an **openEuler 24.03 (aarch64)** Linux engine (guest) runs STILTS,
astroquery/pyvo, lightkurve and MIST isochrones; both sides share a project directory.

## 这是什么

- 面向**星团/恒星研究**的端到端流程，基于 `astropy` / `astroquery` / `pyvo` / **STILTS** / `lightkurve` / **`sciplot`（DSHM `scifig` skill 的绘图库）**；
- 每步都有可直接复制的代码或命令，以及“为什么这样做”的依据；
- 记录常见坑（DBSCAN 参数、周期图半周期、等时线文件格式、VizieR 镜像等），避免重复试错。

## 内容结构

```
astro-research/            # 主流程与参考
├── astro-research.md      # 主 skill：边界、流程、坑
├── refs/
│   ├── data-sources.md    # 数据源清单（取数入口/注册）
│   ├── mirrors.md         # 推荐端点（VizieR/MAST/IRSA/HEASARC…）
│   ├── stilts.md          # STILTS 操作与快查工作流
│   ├── isochrone-mist.md  # MIST 等时线（文件三件套/读取）
│   ├── tess-lightcurve.md # TESS 光变（周期图/相位折叠）
│   ├── literature.md      # 文献检索（arXiv/OpenAlex/Crossref）
│   ├── target-dossier.md  # 目标调研
│   ├── scaffold.md        # 项目脚手架
│   └── ngc188-case.md     # NGC 188 已验证案例
└── scripts/
    └── download_mist.py   # 大文件多线程下载

examples/
├── ngc188/scripts/        # 老疏散星团：成员/King/运动学/CMD/等时线
└── m44/scripts/           # 近距星团：成员分离 + TX Cnc 光变
```

## 实测环境

本 skill 在一台**华为鸿蒙 PC** 上实测，覆盖两层系统：

| 层 | 系统 | 承担的工作 |
|---|---|---|
| 宿主 | HarmonyOS（鸿蒙 PC） | DSHM 运行、skill 调度、宿主侧 Python 出图（sciplot） |
| 融合引擎 | openEuler 24.03 LTS（aarch64） | STILTS、astroquery/pyvo、lightkurve、MIST 等时线 |
| 数据交换 | 共享目录 | 宿主与引擎读写同一项目目录（`data/`、`products/`、`figs/`） |

形态：**DSHM（DeepSeek Harness）skill**——`astro-research.md` 为主文件，`refs/` 为按需加载的配方。

## 环境要求

- Python 3.10+（推荐 3.11）
- 包：`astropy`、`astroquery`、`pyvo`、`pandas`、`scikit-learn`、`emcee`、`corner`、`dustmaps`、`sep`、`healpy`、`arxiv`、`lightkurve`、`photutils`
- **STILTS**：下载 jar 与 JDK 21，把 `stilts` 命令放进 PATH
- 可选：`sciplot`（**DSHM `scifig` skill 的绘图库**，出版级出图；仓库不含该库）

## 安装

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -i https://pypi.tuna.tsinghua.edu.cn/simple \
  astropy astroquery pyvo pandas scikit-learn emcee corner \
  dustmaps sep healpy arxiv lightkurve photutils
```

STILTS：

```bash
# 下载 topcat/stilts（见 http://www.starlink.ac.uk/stilts/）
# 需要 JDK 21；把 stilts 脚本与 jar 放到同一目录并加入 PATH
```

> 出图说明：本仓库的示例图由 **DSHM（DeepSeek Harness）的 `scifig` skill** 调用其绘图库 `sciplot` 生成
> （`sciplot` 是独立工具，不随本仓库分发）。若改用 matplotlib 重新实现，数据与图内容一致。

## 快速开始（M44）

```bash
cd examples/m44
python scripts/01_query.py      # VizieR 取数（CG2020/2MASS/Gaia）
sh scripts/02_match.sh          # STILTS tmatch2 + tcopy
python scripts/02_analysis.py   # 成员判定 + King + CMD 数据
python scripts/03_figs.py       # 出图（sciplot，DSHM scifig skill 的绘图库）
python scripts/04_tess.py       # TESS 光变（lightkurve）
python scripts/05_tess_figs.py  # 光变/折叠/周期图
```

脚本默认把数据放在项目内 `data/`、成果放 `products/`、图放 `figs/`；首次运行需要联网下载公开数据。

## 工作流原则

1. **STILTS 快查**（`plot2d`/`plothist`，秒级）——确认数据形状、坐标范围、筛选条件；
2. **Python 分析**——成员判定、拟合、统计；
3. **sciplot 出图**——正式图过合规检查（无网格、字号、色盲编码）。

判断标准：**图只给自己看 → STILTS；图要给别人看/投稿 → sciplot。**

## 数据源

推荐端点（VizieR、MAST、IRSA、HEASARC、arXiv/OpenAlex/Crossref、Sesame）见
[`astro-research/refs/mirrors.md`](astro-research/refs/mirrors.md)。均为公开接口，无需注册。

## 案例

- **NGC 188**：VizieR 取数 → STILTS 匹配 2MASS → 成员（DBSCAN/GMM）→ King/质量分层/运动学 → CMD + MIST 等时线；
- **M44**：1.2° Gaia 天区 → 切条件成员（486 颗）→ CMD → TESS 光变（TX Cnc，周期 0.383 d 的相接双星）。

## 效果预览

### M44（Praesepe）— sciplot 正式图

| CMD | 自行平面 | 视差分布 | 空间分布 |
|---|---|---|---|
| ![CMD](examples/m44/figs/m44_cmd.png) | ![PM](examples/m44/figs/m44_pm.png) | ![Parallax](examples/m44/figs/m44_parallax.png) | ![Sky](examples/m44/figs/m44_sky.png) |

| 光变（TX Cnc，0.8 d） | 相位折叠 | 周期图 | 径向密度 |
|---|---|---|---|
| ![LC](examples/m44/figs/m44_txcnc_lc.png) | ![Fold](examples/m44/figs/m44_txcnc_folded.png) | ![PG](examples/m44/figs/m44_txcnc_pg.png) | ![Density](examples/m44/figs/m44_density.png) |

### STILTS 快查图（skill 控制生成，仅作数据检查）

> 以下由本 skill 的 STILTS 快查流程（`plot2d` / `plothist`）生成，用于确认数据形状与筛选条件；
> **不是交付图**——正式图见上。

| STILTS CMD | STILTS 自行 | STILTS 视差 |
|---|---|---|
| ![STILTS CMD](examples/m44/figs/stilts_cmd.png) | ![STILTS PM](examples/m44/figs/stilts_pm.png) | ![STILTS Hist](examples/m44/figs/stilts_hist.png) |

### NGC 188 — sciplot 正式图

| CMD + MIST 等时线 | 自行平面 | King 剖面 | 质量分层 |
|---|---|---|---|
| ![NGC 188 iso](examples/ngc188/figs/ngc188_cmd_iso.png) | ![NGC 188 pm](examples/ngc188/figs/ngc188_pm.png) | ![NGC 188 king](examples/ngc188/figs/ngc188_density_king.png) | ![NGC 188 mass](examples/ngc188/figs/ngc188_mass_seg.png) |

其余图（CMD、空间分布、视差、光度函数）在 [`examples/ngc188/figs/`](examples/ngc188/figs/)。

## 说明

- 本仓库**不包含数据文件**，数据由脚本从公开档案下载；
- 代码与文字为研究流程示例，按 **MIT License** 使用；
- 使用这些数据/服务时，请按各自要求引用（VizieR、MAST、IRSA、HEASARC 等）。

## 问题反馈

- 优先在 [Issues](https://github.com/KongBai-lab/dsh-skill-astro-research/issues) 提交，便于公开跟踪。
- 不便公开时（含安全问题），发邮件到 **KongBaiLab@yeah.net**。

## License

MIT
