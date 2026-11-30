# STILTS 操作速查

入口：`stilts <task> [args]`（包装脚本 → `~/astro/jdk21/bin/java -jar stilts.jar`）。
所有命令在 Linux 终端跑；数据与脚本放同一目录。

## 0. 常用任务表

| 任务 | 用途 | 典型命令 |
|---|---|---|
| `tmatch2` | 两表交叉匹配（sky / 任意列） | 见 §1 |
| `tskymatch2` | 仅按位置匹配（简写） | 见 §2 |
| `tmatchn` | N 表匹配 | `tmatchn ...` |
| `tpipe` | 过滤/派生列/选择列 | `tpipe in=a.vot out=b.vot cmd='select PMemb>0.5'` |
| `tcopy` | 格式转换 | `tcopy in=a.vot out=a.ecsv ofmt=ecsv` |
| `tstat` | 统计 | `tstat in=a.vot cmd='stats PMemb'` |
| `tsort` | 排序 | `tsort in=a.vot out=b.vot key=Gmag` |
| `tcat` | 纵向合并多表 | `tcat in='a.vot b.vot' out=m.vot` |
| `tjoin` | 按键连接 | `tjoin in1=a.vot in2=b.vot ...` |
| `tquery` | 查 VO 服务（TAP/Cone） | 一般直接用 astroquery 更省事 |

## 1. tmatch2（交叉匹配，最常用）

```bash
stilts tmatch2 \
  in1=data/members.vot in2=data/2mass.vot \
  matcher=sky \
  values1='RA_ICRS DE_ICRS' values2='RAJ2000 DEJ2000' \
  params=1 join=1and2 out=data/match.vot
```

- `values1/values2`：两组坐标列，**含空格必须单引号**；
- `params=1`：sky matcher 的匹配半径，单位 arcsec；
- `join`：`1and2` 只留匹配行；`1or2` 并集；`all1` 保留表 1 全部（未匹配补空）；`1not2` 仅表 1 未匹配；
- `find=all|best|best1|best2`：一对多时选哪个（默认 best）；
- `fixcols=dups|all|none`：列名冲突时加后缀；`suffix1/suffix2` 自定义后缀；
- `omode=out|stats|count|meta`：`stats` 只输出匹配统计（不写表），`count` 只数行。

验证匹配质量：

```bash
stilts tstat in=data/match.vot cmd='stats Separation'
```

- `Separation` 列是匹配角距（arcsec）；1″ 命中数 vs 0.5″ 命中数是标准检查（NGC 188：1″→858/870）。

## 2. tskymatch2（位置匹配简写）

```bash
stilts tskymatch2 in1=a.vot in2=b.vot \
  ra1=RA_ICRS dec1=DE_ICRS ra2=RAJ2000 dec2=DEJ2000 \
  error=1 join=1and2 out=match.vot
```

- `error` 单位 arcsec，等价于 tmatch2 的 `params`；
- 不支持多列组合匹配；要按 `pmRA pmDE` 这类匹配用 tmatch2。

## 3. tpipe（清洗/派生列）

```bash
# 行过滤
tpipe in=a.vot out=b.vot cmd='select PMemb > 0.5 && Gmag < 18'

# 加派生列（J-K）
tpipe in=a.vot out=b.vot cmd='addcol "J-K" "Jmag-Kmag"'

# 只保留部分列
tpipe in=a.vot out=b.vot cmd='keepcols "Source Jmag Hmag Kmag"'
```

- `select` 支持 `&&`/`||`/比较/函数；
- 列名含空格或特殊字符时用双引号包住。

## 4. 格式转换

```bash
tcopy in=members.vot out=members.ecsv ofmt=ecsv    # 保留列元数据
tcopy in=members.vot out=members.csv  ofmt=csv
tcopy in=members.vot out=members.fits ofmt=fits
```

- VOTable 是交换默认；ECSV 适合 Python/pandas 读写；
- 输出 FITS 只用于图像/光谱产品，星表用 VOTable/ECSV。

## 5. 常见坑

1. **引号**：含空格的参数值（`values1='RA DE'`、`cmd='select ...'`）必须单引号；shell 层不要再套双引号。
2. **大表内存**：默认堆内存有限；先 `tpipe` 缩列/缩行再匹配；>10⁶ 行建议分段。
3. **join 语义**：`1and2` 会丢掉未匹配行；要保留全部用 `all1` 或 `1or2`。
4. **列名冲突**：两张表都有 `RA` 时用 `fixcols=dups` 或 `suffix1/suffix2`。
5. **失败排查**：`stilts <task> -help` 看该任务参数；报错通常是参数名拼错或值缺引号。
6. **单位**：`params`/`error` 是 arcsec；`tpipe` 里角度函数用度。
7. **输出格式**：`ofmt` 不写会按扩展名猜；写 `.vot` 最好显式 `ofmt=votable`。

## 6. 与 Python 的分工

- STILTS：批量、大表、格式转换、交叉匹配、快速统计（JVM 里跑，稳定）；
- Python：需要复杂逻辑/循环/与 astropy 对象交互时（如 DBSCAN、GMM、出图数据准备）。
- 典型流水线：`astroquery 取数 → STILTS 匹配/转换 → Python 筛选/分析 → sciplot 出图`；
- **字符串筛选别用 STILTS select**：`Qflg=="AAA"` 会被 CLI 拆成多余参数（实测报 `Unused arguments`）；`Qflg`/`Cflg` 这类质量筛选放 Python，STILTS 只做 `tmatch2`/`tcopy`；
- 已验证流水线（NGC 188）：`tmatch2` → `tcopy` 转 CSV → Python 筛选（565/858）→ 分析。

## 7. 省时间用法（效果不打折）

- **先 `omode=stats` 看匹配率**：不写大文件、几秒出统计；确认 `params`/`join` 正确后再全量写表；
- **先缩列再匹配**：`tpipe cmd='keepcols "RA_ICRS DE_ICRS pmRA pmDE Gmag"'`，内存和时间都降；
- **批量多表匹配**：`runner=parallel`（多核），但每张表都要检查 `Separation` 中位数与匹配率；
- **匹配后必查三项**：匹配率（vs 总数）、`Separation` 中位数、容差变化（1″ vs 0.5″）的匹配数变化；
- **字符串/复杂条件筛选放 Python**：STILTS `select` 对 `==`/`&&` 支持差（实测 `Unused arguments`），别硬掰；
- **格式转换用 `tcopy`**：VOTable→CSV 保留列元数据，比手写 Python 快且稳。

原则：**STILTS 做批量、机械、格式的事；Python 做逻辑、判断、复杂条件的事**。交界处做行数/匹配率核对，保证效果。

## 8. 看图工作流（先快查，再交付）

1. **STILTS 快查（10 秒内）**——确认数据形状，不当交付物：
   ```bash
   # 散点：CMD / 自行
   stilts plot2d in=data/gaia.vot xdata='BP-RP' ydata='Gmag' \
     xlo=0.3 xhi=2.3 ylo=5 yhi=17 yflip=true \
     subset1='pmRA>-38&&pmRA<-34&&...' colour1=005AB5 \
     xpix=800 ypix=600 out=figs/quick_cmd.png ofmt=png
   # 直方图：视差/星等分布
   stilts plothist in=data/gaia.vot xdata='Plx' xlo=0 xhi=8 \
     colour1=005AB5 xpix=800 ypix=600 out=figs/quick_hist.png ofmt=png
   ```
   - 用途：检查坐标范围/分布/离群/空值、匹配是否合理、筛选条件是否正确；
   - 带网格、默认配色、轴标签简单——**不追求好看**。

2. **Python 分析**：成员判定（切条件/GMM）、拟合、统计。

3. **sciplot 交付图**：正式图过合规检查（无网格、字号、色盲编码、多序列线型双编码）。

**判断标准：图只给自己看 → STILTS；图要给别人看/投稿 → sciplot。**
STILTS `plot2d`/`plothist` 不满足 Nature/AAS 规范，别直接交。
