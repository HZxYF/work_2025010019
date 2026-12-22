# 第 4 周实习报告

姓名：孔宏泽　　组号：组 4　　学号：2025010019　　周次：第 4 周

提交日期：2026 年 12 月 22 日

实习方向：基于小车的定点巡检与拍照

GitHub 仓库：<https://github.com/HZxYF/work_2025010019>

本周目录：`lab_a/` 是地图标识对应的场地目录（site.yaml + waypoints.yaml），
`errors/` 是错误副本，`scripts/` 是代码，`output/` 是生成的 JSON 和日志，
`images/` 是图。

---

## 这周做了什么

这周没有 ROS 节点，是纯 Python 的活，做三件事：

1. 画一张带尺寸的俯视图，选一个停车点，算出停车点到设备的方向，写成 yaml
2. 写校验器，检查 yaml 的格式和停车边界，再做两份错误副本试试能不能查出来
3. 把校验通过的点导出成目标位姿 JSON，再从四元数反推回角度，看有没有偏

最后的结论是：点位 `station_1` 在 (1.2, 0.8)，车头朝向 33.69°，
导出成四元数后读回来还是 33.69°，和停车点指向设备的方向一致。

---

## 一、任务 1：计算朝向并编写配置

### 1.1 场地和俯视图

地图标识取 `lab_a`。在 map 平面上，0° 指向 +x，逆时针为正，长度单位是米。
我自己定的场地是这样的：

- 原点 O 在 (0, 0)
- 矩形停车区：x 从 -1.0 到 4.5，y 从 -1.5 到 3.5（宽 5.5 m，高 5.0 m）
- 停车点 P：`station_1`，坐标 (1.2, 0.8)
- 设备点 D：(3.6, 2.4)

画出来加了标注的俯视图是这样：

![地图 lab_a 俯视图](../images/01-map-topview.png)

*图 1：地图 lab_a 的俯视图。标了原点、+x / +y 轴、矩形停车区边界和尺寸（5.5 m × 5.0 m）、
停车点 station_1 (1.2, 0.8)、设备 D (3.6, 2.4)，以及从停车点指向设备的蓝色箭头（yaw = 33.69°）*

选点时特意让两个方向分量都非零，而且绝对值不相等：

```
Δx = 3.6 - 1.2 = 2.4 m
Δy = 2.4 - 0.8 = 1.6 m
```

|Δx| = 2.4 不等于 |Δy| = 1.6，也不是 45° 这种特殊角。

### 1.2 方向计算

相机朝车头安装，所以车头朝向就是"停车点 → 设备"这个方向。

![atan2 方向计算](../images/02-atan2-compute.png)

*图 2：把 Δx、Δy 画成直角三角形的两条直角边，θ 就是 atan2(Δy, Δx)*

计算过程：

```
Δx = x_D − x_P = 3.6 − 1.2 = 2.4 m
Δy = y_D − y_P = 2.4 − 0.8 = 1.6 m
θ  = atan2(Δy, Δx) = atan2(1.6, 2.4) = 0.588003 rad
   = 0.588003 × 180 / π = 33.690°
```

用 `atan2` 而不是 `atan(Δy/Δx)`，是因为它能根据两个分量的符号判断出在第几象限，
直接给出 (−180°, 180°] 内的角度。本题两个分量都是正的，所以在第一象限，
结果就是 +33.69°。如果 x 是负的，`atan` 会和实际差 180°，`atan2` 不会。

### 1.3 两个配置文件

**`lab_a/site.yaml`** —— 场地配置：

```yaml
map_id: lab_a
bounds:
  xmin: -1.0
  xmax: 4.5
  ymin: -1.5
  ymax: 3.5
device:
  x: 3.6
  y: 2.4
```

**`lab_a/waypoints.yaml`** —— 点位配置：

```yaml
frame: map
points:
- name: station_1
  x: 1.2
  y: 0.8
  yaw: 33.69
```

字段说明：

| 文件 | 字段 | 值 | 含义 |
| :--- | :--- | :--- | :--- |
| site.yaml | map_id | lab_a | 地图标识，和目录名一致 |
| site.yaml | bounds | xmin/xmax/ymin/ymax | 矩形停车区边界 |
| site.yaml | device | x, y | 设备位置 |
| waypoints.yaml | frame | map | 参考系，坐标都在 map 平面解释 |
| waypoints.yaml | points | 列表，只含 1 个点 | 巡检点 |
| waypoints.yaml | name | station_1 | 点名，非空 |
| waypoints.yaml | x, y | 1.2, 0.8 | 停车点坐标 |
| waypoints.yaml | yaw | 33.69 | 车头朝向，单位是**度** |

两个文件都放在以地图标识命名的 `lab_a/` 目录里，按所选场地（lab_a）读取。

### 1.4 生成代码

配置不是手抄的，是 `scripts/make_configs.py` 算出来写的：

```python
import math
from pathlib import Path
import yaml

MAP_ID = "lab_a"
BOUNDS = {"xmin": -1.0, "xmax": 4.5, "ymin": -1.5, "ymax": 3.5}
PARKING = {"name": "station_1", "x": 1.2, "y": 0.8}
DEVICE = {"x": 3.6, "y": 2.4}


def heading(parking, device):
    dx = device["x"] - parking["x"]
    dy = device["y"] - parking["y"]
    yaw_deg = math.degrees(math.atan2(dy, dx))
    return dx, dy, yaw_deg


def main():
    dx, dy, yaw_deg = heading(PARKING, DEVICE)
    print("Δx = %.3f  Δy = %.3f  θ = %.3f°" % (dx, dy, yaw_deg))

    out_dir = Path(__file__).resolve().parent.parent / MAP_ID
    out_dir.mkdir(parents=True, exist_ok=True)

    site = {"map_id": MAP_ID, "bounds": BOUNDS, "device": DEVICE}
    waypoints = {"frame": "map",
                 "points": [{"name": PARKING["name"], "x": PARKING["x"],
                             "y": PARKING["y"], "yaw": round(yaw_deg, 3)}]}

    with open(out_dir / "site.yaml", "w", encoding="utf-8") as f:
        yaml.safe_dump(site, f, sort_keys=False, allow_unicode=True)
    with open(out_dir / "waypoints.yaml", "w", encoding="utf-8") as f:
        yaml.safe_dump(waypoints, f, sort_keys=False, allow_unicode=True)
```

实际跑起来输出：

```
Δx = 3.600 - 1.200 = 2.400 m
Δy = 2.400 - 0.800 = 1.600 m
θ = atan2(Δy, Δx) = atan2(1.600, 2.400) = 0.588003 rad
θ = 33.690°
两个分量检查: Δx≠0: True, Δy≠0: True, |Δx|≠|Δy|: True
```

### 1.5 一处调整：停车点从 (1.2, 2.4) 改到 (1.2, 0.8)

最初我把停车点定在 (1.2, 2.4)，设备 (3.6, 2.4) 不变。这时：

```
Δx = 2.4 m,  Δy = 0.0 m
yaw = atan2(0, 2.4) = 0.000°
检查: Δy≠0 → False
结论: 不符合要求
```

画面上的箭头正好沿 +x，和 x 轴重合。任务书要求"Δx、Δy 都非零且绝对值不相等"，
这里 Δy = 0，不满足条件。

**调整理由**：把停车点沿 y 方向从 2.4 挪到 0.8，得到 Δy = 1.6。

**复测前后的结果**：

| 项目 | 调整前 停车点 (1.2, 2.4) | 调整后 停车点 (1.2, 0.8) |
| :--- | :--- | :--- |
| Δx | 2.400 m | 2.400 m |
| Δy | 0.000 m | 1.600 m |
| yaw | 0.000° | 33.690° |
| Δy≠0 | ✗ | ✓ |
| \|Δx\|≠\|Δy\| | ✓ | ✓ |
| 结论 | 不符合要求 | 符合要求 |

调整后重新跑了 `make_configs.py → validate_config.py`（20 项全 PASS）→
`export_goal.py` → `readback_check.py`（角差 0.000°），全部通过。
这一步的对比输出存在 `output/adjust_record.txt`，是 `scripts/adjust_record.py` 打印的。

---

## 二、任务 2：检查格式和停车范围

### 2.1 校验器做了什么

`scripts/validate_config.py` 用 `yaml.safe_load` 读两份配置，然后逐项检查。
格式和位置分开看：

**格式类**（site.yaml 的 S01–S09，waypoints.yaml 的 W01–W08）：

- 两个文件都能被 `yaml.safe_load` 解析，顶层是映射（不是列表、不是字符串）
- 必填字段齐不齐：site 要 `map_id`、`bounds`、`device`，point 要 `name`、`x`、`y`、`yaw`
- `map_id` 是非空字符串，且**它所在的目录名就是 map_id**（这里是 lab_a）
- `bounds` 里四个值都有，而且都是**有限数值**：
  `isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)`
  —— 布尔值在 Python 里是 int 的子类，所以专门排掉；NaN、±Inf 用 isfinite 排掉
- 边界顺序：`xmin < xmax` 且 `ymin < ymax`
- `frame == "map"`
- `points` 是列表，而且**只含一个点**
- `name` 是非空字符串；`x`、`y`、`yaw` 是有限数值
- `device` 的 x、y 是有限数值

**位置类**（W09–W11）：

- `xmin <= x <= xmax`：闭区间，两端都算在范围内
- `ymin <= y <= ymax`
- 两个都满足 → 点位在停车区闭区间内

**边界不是写死在程序里的**，是从 `site.yaml` 里读出来的 `bounds` 传进去用的。

### 2.2 原配置：20 项全 PASS

在 `lab_a/` 上跑校验器：

```
[PASS] S01  site.yaml 可解析且顶层是映射
[PASS] S02  必填字段 map_id / bounds / device 齐全
[PASS] S03  map_id 是非空字符串  ->  'lab_a'
[PASS] S04  site.yaml 所在目录名 == map_id  ->  'lab_a' vs 'lab_a'
[PASS] S05  bounds 是映射且含 xmin/xmax/ymin/ymax
[PASS] S06  bounds 四个值都是有限数值
[PASS] S07  边界顺序正确: xmin(-1.000) < xmax(4.500), ymin(-1.500) < ymax(3.500)
[PASS] S08  device 是映射且含 x/y
[PASS] S09  device 的 x/y 是有限数值
[PASS] W01  waypoints.yaml 可解析且顶层是映射
[PASS] W02  参考系 frame == 'map'  ->  'map'
[PASS] W03  points 是列表
[PASS] W04  points 只含一个点（单点列表）  ->  实际 1 个
[PASS] W05  点位是映射
[PASS] W06  点位必填字段 name/x/y/yaw 齐全
[PASS] W07  name 是非空字符串  ->  'station_1'
[PASS] W08  x、y、yaw 都是有限数值
[PASS] W09  x=1.200 在闭区间 [-1.000, 4.500] 内
[PASS] W10  y=0.800 在闭区间 [-1.500, 3.500] 内
[PASS] W11  点位 (1.200, 0.800) 在停车区闭区间内
----------------------------------------------------------------------
小计: 20 项，通过 20，失败 0 -> 合格
```

退出码 0。整份记录在 `output/validate_log.txt`。

### 2.3 两份错误副本

**副本一 `errors/missing_field_waypoints.yaml`**：把 `yaw` 这一行删掉。

```yaml
frame: map
points:
- name: station_1
  x: 1.2
  y: 0.8
```

跑校验器，到 W06 就红了：

```
[PASS] W04  points 只含一个点（单点列表）  ->  实际 1 个
[PASS] W05  点位是映射
[FAIL] W06  点位必填字段 name/x/y/yaw 齐全  -> 缺少: ['yaw']
[PASS] W07  name 是非空字符串  ->  'station_1'
[FAIL] W08  x、y、yaw 都是有限数值  -> 不是有限数: ['yaw'] ({'yaw': None})
----------------------------------------------------------------------
小计: 17 项，通过 15，失败 2 -> 不合格
```

退出码 1。

**副本二 `errors/out_of_bounds_waypoints.yaml`**：把 y 从 0.8 改成 4.2，
其余不变（x=1.2 还在范围内，y=4.2 超出 ymax=3.5）。

```yaml
frame: map
points:
- name: station_1
  x: 1.2
  y: 4.2
  yaw: 33.69
```

这次格式全对，位置检查挂：

```
[PASS] W08  x、y、yaw 都是有限数值
[PASS] W09  x=1.200 在闭区间 [-1.000, 4.500] 内
[FAIL] W10  y=4.200 在闭区间 [-1.500, 3.500] 内  -> 越界 +0.700 m
[FAIL] W11  点位 (1.200, 4.200) 在停车区闭区间内
----------------------------------------------------------------------
小计: 20 项，通过 18，失败 2 -> 不合格
```

退出码 1。

### 2.4 原文件和副本的判断对比

| 情况 | 格式检查 | 位置检查 | 判定 | 退出码 |
| :--- | :--- | :--- | :--- | :---: |
| 原文件 lab_a/waypoints.yaml | 全 PASS | 全 PASS | 合格 | 0 |
| 副本一：删掉 yaw | W06 FAIL 缺 yaw；W08 FAIL | 未执行（数值字段不全） | 不合格 | 1 |
| 副本二：y 改成 4.2 | 全 PASS | W10 FAIL：y=4.200 超出 ymax=3.500，越界 +0.700 m | 不合格 | 1 |

**具体错误和修正办法：**

- 副本一缺的是 `yaw` 字段。`yaml.safe_load` 照样能读出来，但 `pt.get("yaw")` 是
  `None`，W06 报"缺少: ['yaw']"，W08 报"不是有限数"。**修正**：在 `points[0]` 里补回
  `yaw: 33.69`。yaw 不能瞎填，要么用 `atan2(Δy, Δx)` 重新算，要么沿用它原来的值。
- 副本二的 y 越界：`x=1.2` 在 [−1.0, 4.5] 内没毛病，但 `y=4.2` 超出上界 3.5，
  超了 `4.2 − 3.5 = 0.7 m`。**修正**：把 y 改回停车区范围内的值（比如 0.8），
  即回到原配置。

副本一之所以位置检查没执行，是因为 yaw 已经不是有限数值，`bad_num` 非空，
校验器就跳过了 W09–W11 —— 位置检查要 x、y 都是有效数字才有意义。

---

## 三、任务 3：输出并反查目标位姿

### 3.1 导出 goal_preview.json

`scripts/export_goal.py` 先调一遍 `validate_config.validate()`，只有全部 PASS 才继续。
然后按任务书要求写四个顶层字段：

```json
{
  "name": "station_1",
  "frame_id": "map",
  "position": {
    "x": 1.2,
    "y": 0.8,
    "z": 0.0
  },
  "orientation": {
    "x": 0.0,
    "y": 0.0,
    "z": 0.2897835846976514,
    "w": 0.9570921972515392
  }
}
```

生成四元数只用纯偏航公式：

```python
theta = math.radians(yaw_deg)       # 33.69° -> 0.588001 rad
qz = math.sin(theta / 2.0)          # 0.289784
qw = math.cos(theta / 2.0)          # 0.957092
# (x, y, z, w) = (0, 0, sin(θ/2), cos(θ/2))
```

z 坐标固定 0（map 平面内运动）。校验一下模长：`z² + w² = 0.2897835846976514² +
0.9570921972515392² = 1.000000000000`，是单位四元数。

### 3.2 读回核对

`scripts/readback_check.py` 把 JSON 读回来，用任务书给的公式还原角度：

```
θ = 2 · atan2(z, w)
  = 2 · atan2(0.289784, 0.957092)
  = 0.588001 rad
  = 33.690°
```

转成度之后折算到 [0, 360)：`yaw_norm = yaw_deg % 360`，得 33.690°。

角差按整圈折算：`d = (a − b + 180) mod 360 − 180`，结果落在 [−180, 180)。

- 和 waypoints.yaml 里记的 yaw（33.690°）比：`+0.000°`
- 和"停车点 → 设备"的方向（atan2 算出来的 33.690°）比：`−0.000°`

两个角差都远小于容差 0.01°，判定**一致**。

（那个 −0.000068° 是因为 yaw 写成 33.69° 时第三位以后被四舍五入了，
不是真的偏了。）

### 3.3 读回图与方向对照

![读回核对](../images/03-readback-match.png)

*图 3：从 goal_preview.json 读回 quaternion (0, 0, 0.289784, 0.957092)，
2·atan2(z,w) 还原出 33.690°，蓝色箭头和"停车点→设备"方向重合，角差 +0.000°*

### 3.4 改一个"位置合法但朝向错误"的副本

把 `yaw` 从 33.69 改成 58.69（多了 25°），位置不动，另存为
`errors/wrong_yaw_waypoints.yaml`，再用导出脚本生成
`output/goal_preview_wrong_yaw.json`。

这时读回：

```
四元数 (0, 0, 0.490067, 0.871685)
θ = 2·atan2(0.490067, 0.871685) = 1.024334 rad = 58.690°
与设备方向(33.690°)的角差 = +25.000°
结论: ★ 发现偏向：与设备方向相差 25.000°，超出容差 0.01°
```

![朝向错误副本被检出](../images/04-readback-wrong.png)

*图 4：位置没变（校验照样通过），但读回的角度是 58.690°，
红色箭头偏到了设备方向的左边 25°，被读回核对检出*

**能不能发现偏向：能。** 位置校验管不到朝向——这个副本的位置 (1.2, 0.8) 在范围内，
校验器全部 PASS。但读回核对拿四元数还原出的角度和设备方向一比，
+25° 的差立刻暴露。这说明"位置合法"和"朝向正确"要分开检查。

**最终保留的是正确目标** `output/goal_preview.json`（33.69° 那份），
错误副本只作为对照留在 output 里。

---

## 四、运行方法

在 Week4 根目录下，按顺序：

```
# 任务1：生成场地与点位配置（读参数 -> atan2 -> 写 yaml）
python scripts/make_configs.py

# 任务2：校验原配置（应 20 项全 PASS）
python scripts/validate_config.py

#        在校验两份错误副本（都应 FAIL）
python scripts/validate_config.py --waypoints errors/missing_field_waypoints.yaml
python scripts/validate_config.py --waypoints errors/out_of_bounds_waypoints.yaml

# 任务3：导出目标位姿
python scripts/export_goal.py

#        导出错误朝向副本
python scripts/export_goal.py --waypoints errors/wrong_yaw_waypoints.yaml \
                             --out output/goal_preview_wrong_yaw.json

#        读回核对（正确目标 + 错误副本）
python scripts/readback_check.py

# 复现四张图
python scripts/make_figures.py
```

依赖只有 `PyYAML` 和 `matplotlib`（画图用），Python 3 自带 `math`、`json`。

日志文件都在 `output/`：`validate_log.txt`（逐项检查记录）、
`export_goal_log.txt`、`readback_log.txt`、`adjust_record.txt`。

---

## 五、小结

**这周的三个"[数值] 要分开看"：**

一是**字段格式和位置**。副本一缺 yaw，`yaml.safe_load` 根本不报错——它能解析成功，
但语义上字段不全。副本二格式一点毛病没有，数值却在边界外。所以校验要分两层做，
不能只靠"能不能读出来"。

二是**位置合法和朝向正确**。朝向错误的副本位置完全合法，位置校验一路绿灯；
只有把四元数解开、和"停车点到设备"的方向比，才看得出偏了 25°。

三是**度还是弧度**。yaml 里存的是度（33.69），四元数必须用弧度算（0.588）；
`atan2` 返回弧度，`math.radians` / `math.degrees` 来回换。混了就会得到很离谱的数。

**关于四元数**：纯偏航的四元数就是 (0, 0, sin(θ/2), cos(θ/2))，z 和 w 两个分量
就够还原 θ = 2·atan2(z, w)。下周车上要用的 PoseStamped 里的 orientation 就是
这一套四个数，直接拿这个 `goal_preview.json` 填进去就行。

**下周**：拿同一个目标位姿，在车上实测到达情况。按任务书说的，上车前要重新实测
一遍这个目标，因为地图和实际场地可能有偏差。

---

## 附：文件说明

| 路径 | 内容 |
| :--- | :--- |
| `lab_a/site.yaml` | 场地配置（map_id、bounds、device） |
| `lab_a/waypoints.yaml` | 点位配置（frame: map，1 个点） |
| `errors/missing_field_waypoints.yaml` | 错误副本：缺 yaw |
| `errors/out_of_bounds_waypoints.yaml` | 错误副本：y 越界 |
| `errors/wrong_yaw_waypoints.yaml` | 朝向错误副本：yaw 改了 58.69 |
| `scripts/make_configs.py` | 任务 1：算方向、写配置 |
| `scripts/validate_config.py` | 任务 2：格式 + 位置校验器 |
| `scripts/export_goal.py` | 任务 3：导出 goal_preview.json |
| `scripts/readback_check.py` | 任务 3：读回、还原角度、比方向 |
| `scripts/make_figures.py` | 画四张图 |
| `scripts/adjust_record.py` | 记录调整前后对比 |
| `output/goal_preview.json` | 正确目标 |
| `output/goal_preview_wrong_yaw.json` | 朝向错误副本的导出结果 |
| `output/validate_log.txt` | 三份配置的逐项检查记录 |
| `output/readback_log.txt` | 读回核对记录 |
| `output/adjust_record.txt` | 调整前后复测对比 |
| `images/01~04` | 四张图 |

本报告里的数值、输出和图片都是脚本实际跑出来的。
