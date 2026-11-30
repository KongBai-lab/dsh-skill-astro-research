# MIST 等时线：文件三件套与绕坑指南

## 0. 三件套（先看清再下，别下错）

| 文件 | 内容 | 大小 | 用途 |
|---|---|---|---|
| `MIST_v1.2_vvcrit0.4_full_isos.txz` | 16 个 `.iso`，**只有恒星参数、没有星等** | 692 MB | isochrones 默认网格（`MIST_Isochrone`） |
| `MIST_v1.2_feh_*_afe_*_EEPS.txz` | 每个 [Fe/H] 的演化轨迹（`.track.eep`） | ~110 MB/个 | `get_ichrone('mist', tracks=True)` |
| `MIST_v1.2_vvcrit0.4_UBVRIplus.txz` | 带星等的等时线（`.iso.cmd`，含 **2MASS J/H/K**、Gaia、TESS、Kepler） | 160 MB | **直接读表画 CMD，最省事** |

下载源：`http://waps.cfa.harvard.edu/MIST/data/tarballs_v1.2/`（这个站点可达，不是 GitHub）。

## 1. 推荐路线：直接读 UBVRIplus（绕过 isochrones）

```bash
# 多线程下载（大文件标准做法，见 §4）
# 解压
tar -xJf MIST_v1.2_vvcrit0.4_UBVRIplus.txz -C ubvri/
```

```python
import glob, numpy as np
f = sorted(glob.glob("ubvri/*/*feh_p0.00*"))[0]
lines = open(f).readlines()
hdr = next(i for i, ln in enumerate(lines) if ln.lstrip("#").strip().startswith("EEP"))
names = lines[hdr].lstrip("#").split()
data = np.loadtxt(f, skiprows=hdr + 1)

age  = data[:, names.index("log10_isochrone_age_yr")]
j    = data[:, names.index("2MASS_J")]
ks   = data[:, names.index("2MASS_Ks")]
mass = data[:, names.index("initial_mass")]

a0 = np.unique(age)[np.argmin(np.abs(np.unique(age) - np.log10(7e9)))]  # 7 Gyr
sel = np.abs(age - a0) < 1e-6
mu = 5*np.log10(1864.0) - 5        # d=1.864 kpc
ks_app = ks[sel] + mu
jk = j[sel] - ks[sel]
```

画图要点：
- **按 `initial_mass` 排序**再连成线（按 K 排序会连成乱线）；
- 轴：x=J−K，y=K（星等轴反向）；
- 图例放 `lower right`，避免压住 RGB 段。

## 2. isochrones 路线（要完整拟合时）

- 依赖：`gdspy`（需 `python3-devel` + gcc）、`numba`；
- **缓存路径是 `~/.isochrones/mist/`（小写）**，不是 `MIST/tracks`；
- 必须把 tarball 放到 `~/.isochrones/mist/MIST_v1.2_vvcrit0.4_full_isos.txz`；
- 解压目录 `~/.isochrones/mist/MIST_v1.2_vvcrit0.4_full_isos/`（16 个 .iso）。

### 已知坑（实测）
- `isochrones 2.1` 的 BC 表接口有时不可用 → 星等算不出来；
- MIST 官网在线插值 `iso_form.php` 返回空 `<pre></pre>`（不可用）；
- `get_ichrone` 只支持 `mist`（Dartmouth 在 2.1 已移除）。

## 3. pandas 3 兼容补丁（isochrones 2.1）

装完后若报错，在 `site-packages/isochrones/` 下打：

```bash
sed -i 's/delim_whitespace=True/sep=r"\\s+"/g' $(find . -name '*.py')
# to_hdf 的 key 改关键字参数（逐处检查）
# tarfile.open(tarball) -> tarfile.open(tarball, "r:xz")
```

重装 isochrones 后补丁会丢，需重打；记录改过的文件：`grid.py`、`models.py`、`bc.py`、`fit.py`、`summary.py`、`starmodel.py`、`mist/models.py`。

## 4. 多线程下载（>50 MB 或境外站点的标准做法）

单线程较慢时，用 8 线程 Range 下载可明显提速；16 线程通常不再涨（线路封顶）。

```bash
setsid python3 <本 skill>/scripts/download_mist.py "<url>" > dl.log 2>&1 < /dev/null &
```

脚本特性：8 线程 Range 分块、断点续传、自动合并、进度日志。

## 5. 验收清单

- [ ] 列名里确有 `2MASS_Ks`、`2MASS_J`（没有就是下错了包）；
- [ ] 等时线按 mass 排序后 K 单调（不单调说明排序字段错）；
- [ ] 距离模数 μ=5log10(d_pc)−5 算对（1.86 kpc → 11.35）；
- [ ] 图里等时线可见、不被图例遮挡、轴方向正确。
