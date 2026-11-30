# TESS 光变（lightkurve）：下载、周期图、相位折叠

## 0. 前置

- `lightkurve 2.6.0` 已装；**注意它会把 pandas 降到 2.3.3**（依赖 pandas<3），对 astroquery/isochrones 无碍；
- MAST 可达；但 **`astroquery.mast` 的 `query_criteria` 容易超时（实测 150 s+）** → 优先用 lightkurve 搜索。

## 1. 找数据

```python
import lightkurve as lk

sr = lk.search_lightcurve("TX Cnc", mission="TESS")          # 按名称
# 或 lk.search_lightcurve("TIC 175261821", mission="TESS")
# 或 lk.search_lightcurve(SkyCoord(ra, dec, unit="deg"), mission="TESS", radius="30 arcsec")
print(len(sr), sr[:5])
```

- 返回列：sector / author / exptime / target_name；
- 优先 `author="SPOC"`、`exptime=120`（或 20 s）；
- **没有单星 LC 时**：`lk.search_tesscut(coord)` 下 FFI cutout，再 `to_lightcurve()` 做孔径测光（较慢，但可用）。

## 2. 下载与清洗

```python
lc = sr[0].download()
lc = lc.normalize().remove_nans().remove_outliers(sigma=5)
print(len(lc), float(lc.time.min().value), float(lc.time.max().value))
```

## 3. 周期图（Lomb–Scargle）

```python
pg = lc.to_periodogram(method="lombscargle",
                       minimum_period=0.1, maximum_period=2.0)  # 周期范围按目标定
period = float(pg.period_at_max_power.value)
print("peak:", period, "d, power", float(pg.max_power))
```

**W UMa / 食双星陷阱**：双极小 → 最强峰常是**半周期**（2 倍频）。
- 判断：看折叠图两个极小的间隔是否 0.5 相位；若只有 0.25 左右，说明周期取半了；
- 处理：真实周期 = 2 × 峰位（或直接用已知星历）。

## 4. 相位折叠

```python
folded = lc.fold(period=period, normalize_phase=True)   # 必须 normalize_phase
```

- **不传 `normalize_phase` 时 phase 单位是天数**（0..period），图上只会显示中间一段（实测 ±0.19 而非 ±0.5）；
- `normalize_phase=True` 后 phase ∈ [−0.5, 0.5]。

## 5. 保存与出图

```python
# 光变
np.savetxt("products/lc.csv", np.column_stack([t, f, fe]), ...)
# 周期图
np.savetxt("products/pg.csv", np.column_stack([pg.period.value, pg.power.value]), ...)
# 折叠
np.savetxt("products/folded.csv", np.column_stack([folded.phase.value, folded.flux.value]), ...)
```

出图交 sciplot，三张：
1. 光变：x=time−t0（天），y=normalized flux；
2. 相位折叠：x=phase（−0.5..0.5），y=flux；
3. 周期图：x=period（天），y=power。

## 6. 验收清单

- [ ] LC 点数 > 1000，中位 flux ≈ 1；
- [ ] 周期图峰位与折叠图两个极小的间隔一致（约为 0.5 相位）；
- [ ] `fold` 后 phase 覆盖 −0.5..0.5；
- [ ] 图的 xlim/ylim 与数据 min/max 匹配（先打印范围再设轴）；
- [ ] 折叠图无明显相位空洞（有空洞说明周期错或数据有 gap）。

## 7. 已知坑（实测）

| 坑 | 现象 | 处理 |
|---|---|---|
| MAST astroquery 超时 | `query_criteria` 卡 150 s+ | 用 `lk.search_lightcurve`（MAST 直连） |
| lightkurve 降 pandas | 装完 pandas 3→2.3.3 | 无碍，但别在装它之后跑依赖 pandas 3 的代码 |
| 周期图半周期 | 峰在 0.19 d 而真实 0.38 d | 真实周期 ×2，或看两个极小间隔 |
| fold 单位 | phase 只有 ±0.19 | `normalize_phase=True` |
| 无单星 LC | search 返回空 | `search_tesscut` FFI cutout + 孔径测光 |
| 亮星饱和 | 2MASS Qflg 差 | 不影响 TESS 光变（TESS 专测亮星） |
| 图轴范围 | 数据被截到中间一段 | 先打印 phase/flux min/max 再设 xlim/ylim |

## 8. 示例（M44 / TX Cnc）

- 目标：TX Cnc（M44 内 W UMa 相接双星）；
- 数据：TESS Sector 72，SPOC 120 s，16172 点（清洗后 14648）；
- 结果：周期 **0.3830 d**（周期图峰 0.1915 d = 半周期）；双食，主极小约 0.87，双峰不等高（O'Connell 效应）；
- 复现：`astro-data/m44/scripts/04_tess.py`（下载/周期图/折叠）+ `05_tess_figs.py`（sciplot 出图）。
