# 第 5 周实习报告：判断到达与连续停稳

姓名：孔宏泽　　组号：组 4　　学号：2025010019　　周次：第 5 周

提交日期：2026 年 12 月 28 日

实习方向：基于小车的定点巡检与拍照

GitHub 仓库：<https://github.com/HZxYF/work_2025010019>

本周目录：`code/` 是离线读取、判定、场景复测的源码；`config/` 是 Week4 原件、
三点副本和现场目标；`output/` 是各步的结果与日志；`images/` 是图。

---

## 0. 本周结论

现场单点输入是 `week5_stop.bag`，地图 `p3_map`、坐标系 `map`、目标号
`week5_stop_01`，目标位置 x = −5.322054696 m、y = 12.450762265 m，朝向 89.353505°。

这周没有任何导航目标下发、没有控制底盘、没有导出照片，全部是对录包的离线处理。
我用 `run_id = W5-RUN-01`、`goal_id = W5-GOAL-0001` 记录这一轮。录包是手动驾驶，
没有真实的动作结果话题，所以我按现场记录独立标注了一个离线成功事件：

- **离线成功事件**：bag 相对时间 **34.839059 s**，stamp_ns **1797392891506135282**，
  来源 `offline_field_record`。依据是“定位误差第一次 ≤ 0.35 m”的那条实测记录：
  err = 0.349067 m，v = 0.165 m/s（车还在走）。
- 此后计时试了 7 次都被速度打断（最长只到 482.9 ms）。
- **连续计时起点**：**39.993527 s**，i=3809，stamp_ns **1797392896660603735**。
- **唯一确认时刻**：**41.999333 s**，i=4000，stamp_ns **1797392898666409915**，
  累计 **2005.806 ms**。它的前一条 41.988280 s 累计 1994.753 ms，还差 5.25 ms。
- 确认时 v=0、|wz|=0、err=0.074841 m、定位时龄 7.667 ms。
- 整段真实流只确认 **1 次**；确认后 3666 条消息全部记 `already_confirmed_ignored`。
- 交给 Week6 的两张“严格晚于确认时刻”的原始图：42.024208 s 和 42.137379 s
  （stamp_ns 1797392898691284323、1797392898804455831）。确认后共 382 张图。

> 一句话：误差进了 0.35 m 不等于到达成功。要等速度、定位和位置都合格，并且用
> 消息时间连续满 2 s，才发出唯一一次确认；早一条记录（1.9948 s）就是还不够。

---

## 1. 输入从哪里来、怎样复现

### 1.1 输入

| 输入 | 位置 / 说明 |
|---|---|
| `week5_stop.bag` | 组内共享。417,230,621 字节（397.9 MiB），80.491 s，18977 条消息，9 个连接。**不入 Git** |
| 现场目标 | `config/p3_map/week5_stop_01.yaml`，照任务书抄的 p3_map / map / week5_stop_01 |
| Week4 原件 | `config/week4_original/{site.yaml,waypoints.yaml,goal_preview.json}`，原样复制，未改 |
| 三点副本 | `config/lab_a_three_points/{site.yaml,waypoints.yaml}`，只在副本里新增 station_2、station_3 |
| 参数 | `config/params_final.json`（0.35 / 0.05 / 0.05 / 2.0 / 0.05 / 0.30） |

原始录包放在组内共享位置，本地放到
`C:\Users\18747\Documents\week5-task\week5_stop.bag`（也可用环境变量 `WEEK5_BAG`）。
它的使用时段是整段录包：`odom` 的 header.stamp 从 0.004 s 到 80.491 s（相对 bag start）；
判定只从成功事件（34.839 s）之后开始用，之前 3318 条只是 `no_verified_success` 日志。

### 1.2 复现命令

在 `孔宏泽-组4-2025010019-第5周/` 下（Windows，Python 3，`pip install rosbags pyyaml matplotlib numpy`）：

```powershell
python code/step1_extract.py <bag路径>\week5_stop.bag   # 读 bag → output/stream/*.csv
python code/step2_task2.py                              # 阈值统计 + 真实流逐条判定
python code/step3_task1.py                              # Week4 核对 + 三点副本 + 边界检查 + A/B/C 合成
python code/step4_task3.py                              # 10 个场景副本（expected vs actual）
python code/step5_retest.py                             # 单变量复测（v_stop_max 0.10→0.05）
python code/step6_figures.py                            # 本报告 6 张图
python code/step7_handoff.py                            # Week6 确认记录 + 短计时明细
```

`step1_extract.py` 只依赖 `rosbags` 0.11.11 读 ROS1 bag，不启 ROS、不播包。读出来的
CSV 放在 `output/stream/`，后面所有步骤只读 CSV，可脱离 bag 复算。

---

## 2. 三个流的采集戳、坐标系、单位和共同区间

### 2.1 逐流核对

| 流（来自哪个连接） | 条数 | header.stamp 范围（相对 bag start） | 坐标系 | 单位 / 备注 |
|---|---:|---|---|---|
| `/odom`（`/yhs_can_control_node`） | 7667 | 0.004088 → 80.490725 s | frame `odom`，child `base_link` | twist 线速度 m/s、角速度 rad/s；`vy` 恒 0 |
| `/tf` 的 `map→odom`（callerid `/amcl`） | 806 | 0.916106 → 81.367180 s | `map` → `odom` | 只有 x、y、yaw；10 Hz |
| `/amcl_pose`（`/amcl`） | 30 | **−12.275479** → 69.074872 s | frame `map` | 位置 m；stamp 比 bag 时间早约 0.11 s（见下） |
| 原图 `/ascamera_hp60c_ln_1/rgb/image0` | 798 | 0.087319 → 80.441354 s | frame `color0` | 640×480，bgr8，step 1920 |

**共同区间**：`odom ∩ map→odom ∩ 原图` = **0.916106 → 80.441354 s**，长 79.525248 s。
（`/amcl_pose` 的第一条 stamp 是 1797392844.39，比 bag start 早了 12.275 s，是一条
过期到离谱的定位；其余 29 条只比 bag 接收时间早 105–121 ms，中位 110.2 ms。）

**采集间隔**：

- `/odom`：最小 6.929 ms，中位 10.492 ms，p99 11.470 ms，**最大 14.091 ms**（约 95 Hz）。
- `map→odom`：中位 99.965 ms（约 10 Hz），最大 101.315 ms。
- 原图：中位 100.678 ms（约 10 Hz），范围 75.261 → 124.599 ms。
- `/amcl_pose`：中位 1199 ms，最大间隔 24784 ms（36.694 s 之后到 61.478 s 才又来一条）。

**一致性核对**：`/odom` 的 pose(odom 系) 与 `/tf` 的 `odom→base_link` 在 7667 个
相同 stamp 上完全一致，最大差 0.0 m；说明 `/odom` 的 pose 可以直接当作
base_link 在 odom 系下的位姿。`/tf` 里还有 `/base_link→/laser_frame` 2006 条和 3 组
`/tf_static`（各 1 条），本周没用到。

**为什么用 TF 定位而不用 `/amcl_pose`**：`/amcl_pose` 只有 30 条，而且 36.694 s 到
61.478 s 中间空白 24.8 s——正好盖住本次停稳段。它没法提供“足够新”的定位。
我用的是同源的 `map→odom`（amcl 10 Hz 发）复合成 `map→base_link`：每个 odom
样本取“stamp 不晚于当前”的最新一条 `map→odom`，`age = t_odom − t_map_odom`。

另外，`map→odom` 的最后 9 条 stamp 到 81.367 s，比 odom 最后一条（80.491 s）还大；
取“stamp ≤ 当前”的查法自然把它们挡在未来，不会用到。

### 2.2 实车时段

用 v ≤ 0.05 m/s 且 |wz| ≤ 0.05 rad/s 的连续段（间隔 ≤ 50 ms）切出来：

| 时段（s，相对 bag start） | 观察 | 对判定的意义 |
|---|---|---|
| 0.004 → 7.300 | v=0、|wz|=0，初始静止 7.296 s | 还未标成功事件 → 不能确认 |
| 7.300 → 39.994 | 行驶。v 最大 0.254 m/s，|wz| 最大 0.382 rad/s；有多次减速、原地转向 | 多次满足速度但不足 2 s / 被超速打断 |
| **39.994 → 60.403** | 两个阈值连续满足 20.410 s；其中 **40.16 → 59.77 s 严格为 0** | 到达后的真正停稳；**41.999 s 在这里确认** |
| 60.403 → 70.231 | 重新起步并驶离 | 位置误差从 0.075 m 涨到 1.867 m |
| 70.231 → 80.491 | 再次停稳 10.260 s（v、|wz| ≤ 0.05） | 但 **err = 1.867 m > 0.35 m → 不确认** |

**实采低速段**（0.05 < v ≤ 0.15，且持续 ≥ 0.3 s）：7.311–8.266、8.550–9.579、
28.183–28.529、30.472–32.266、35.028–36.466、36.508–37.128、39.112–39.564、
60.414–61.149 s。最长的是 30.472–32.266 s 的 **1.795 s**；成功事件之后最长
35.028–36.466 s 的 **1.438 s**——都不到 2 s。**成功事件之后没有任何 ≥ 2 s 的
实采低速缓行段，持续缓行对照用合成副本（T10），标“待补采”。**

**原地转向**（v ≤ 0.05 但 |wz| > 0.05）：37.516–38.031 s（0.515 s）和
38.241–38.608 s（0.367 s），|wz| 到 0.195 rad/s。它们速度很低、位置也在
0.35 m 内，正是会被“只看线速度”骗过去的地方，被角速度阈值挡下。

![周时间轴：速度、角速度与定位误差](../images/01-timeline-overview.png)

---

## 3. 任务 1：三点配置与目标关联

### 3.1 先核对 Week4 的原件（课堂目标）

读 `config/week4_original/` 的 `site.yaml`、`waypoints.yaml`、`goal_preview.json`：
map_id `lab_a`，bounds x∈[−1.0, 4.5]、y∈[−1.5, 3.5]，device (3.6, 2.4)，
frame `map`，唯一一个点 `station_1` (1.2, 0.8)、yaw 33.69°。atan2(2.4−0.8, 3.6−1.2)
= atan2(1.6, 2.4) = 33.690068°（差 0.000068°）；`goal_preview.json` 的位置一致，
四元数 (z=0.2897835846976514, w=0.9570921972515392) 的模是 1，2·atan2(z,w) 读回
33.6900°。`week4_input_check.csv` 的 11 项全过（`W4-01`…`W4-11`）。原件没有改动。

### 3.2 三点副本

`config/lab_a_three_points/waypoints.yaml` 保留 station_1，再加两个有效点：

| 点名 | x / m | y / m | yaw（存） | atan2(device − point) | 差值 |
|---|---:|---:|---:|---:|---:|
| station_1 | 1.2 | 0.8 | 33.69° | 33.690068° | 0.000068° |
| station_2 | 3.0 | 1.0 | 66.80° | 66.801409° | 0.001409° |
| station_3 | 0.2 | 1.5 | 14.83° | 14.826546° | 0.003454° |

校验（`output/task1/three_points_validation.csv`，14 项全过）：点数 3；点名互不相同；
坐标两两不同；都在 bounds 内；yaw 与 atan2 的差都 < 0.01°；`frame: map`；
list 索引 0/1/2 与 `station_1/2/3` 的名字后缀一致（派发顺序就是列表顺序）。
Week4 原目录 `config/week4_original/` 不动——三点只存在于副本。

![三点副本：从每个网点指向设备的朝向](../images/05-three-points-map.png)

### 3.3 编号规则与事件字段

- `run_id`：一次运行（一轮派发会话），本例 `W5-RUN-01`；三点合成用 `CLS-RUN-01`。
- `goal_id`：**每次派发**一个新号，`W5-GOAL-0001`、`CLS-GOAL-0001/0002/0003`…
  同一点位重新派发也换新号。点位名称（station_1…）是地图里的名字，不是一次派发。
- 时间：一律用消息的 **header.stamp，单位 ns**，以 bag start
  `1797392856667076782` 为 0 的相对秒只在报告里写；`dispatch_ns` 取 bag 起点。
- `source`：`real_odom` / `real_tf_map_odom` / `synthetic_dispatch_test` /
  `offline_field_record` 分开写，离线标注的事件不写成真实导航结果。

事件字段表（完整 22 行在 `output/task1/event_fields.csv`）：

| 组 | 字段 | 类型 / 单位 | 例子 | 含义 |
|---|---|---|---|---|
| 目标 | `map_id` | str | `p3_map` | 地图标识，须与定位一致 |
| 目标 | `point_name` | str | `week5_stop_01` | 点位名；不是 goal_id |
| 目标 | `frame_id` | str | `map` | 参考系，误差只在 map 系里算 |
| 目标 | `x_m` / `y_m` | float, m | −5.322054696 / 12.450762265 | 现场目标坐标 |
| 目标 | `yaw_deg` | float, deg | 89.353505 | 目标朝向（只保存） |
| 派发 | `run_id` | str | `W5-RUN-01` | 一次运行 |
| 派发 | `goal_id` | str | `W5-GOAL-0001` | 每次派发的新目标号 |
| 派发 | `dispatch_ns` | int64, ns | 1797392856667076782 | 派发时刻 |
| 结果 | `status` | int | `3` | GoalStatus；仅 3=SUCCEEDED 可置成功标志 |
| 结果 | `result_source` | str | `offline_field_record` | 成功事件来源（复测时是合成） |
| 结果 | `result_ns` | int64, ns | 1797392891506135282 | 结果时刻（须 ≥ dispatch_ns） |
| 样本 | `stamp_ns` | int64, ns | 1797392896660603735 | odom 的 header.stamp，唯一时钟 |
| 样本 | `v_mps` | float, m/s | 0.0 | hypot(vx, vy)（vy 恒 0） |
| 样本 | `wz_radps` | float, rad/s | 0.0 | abs(angular.z) |
| 样本 | `err_m` | float, m | 0.074841 | 当前定位到目标的平面距离 |
| 样本 | `pose_age_ms` | float, ms | 7.667 | 当前 stamp − map→odom 的 stamp；>300 无效 |
| 判定 | `timer_start_ns` | int64, ns | 1797392896660603735 | 本次连续计时起点（清空为 None） |
| 判定 | `elapsed_ms` | float, ms | 2005.806 | stamp_ns − timer_start_ns |
| 判定 | `state` | enum | ACCUMULATING | WAIT_SUCCESS / ARMED / ACCUMULATING / CONFIRMED |
| 判定 | `reason` | str | accepted_continuing | 这一条的判定原因 |
| 确认 | `confirm_ns` | int64, ns | 1797392898666409915 | 唯一确认时刻 |

### 3.4 关联规则（为什么旧的成功不会串进来）

1. 只有 `run_id`、`goal_id` 都与当前一致、`stamp ≥ dispatch_ns`、`status == 3` 的
   结果才能把 success 置真；否则 `reject_result_old_run / other_goal / before_dispatch /
   not_success_status_N`。成功标志是“当前 run+goal 的”，不是全局的。
2. 每次 `dispatch` 都清 **success 标志、timer_start、last_qual 和触发锁**（n_confirms
   归零）。所以上一轮确认过的状态不会带进新一轮。
3. 有 success 之后，每条速度样本都先复核定位：取 stamp 不晚于当前的最新
   `map→odom`；没有 → `pose_missing`；age < 0 → `pose_from_future`；age > 300 ms →
   `pose_stale`；err > 0.35 → `position_out_of_tolerance`。
   **0.35 m 是含等号的**（`≤`），所以 0.35 通过、0.350001 不通过。
4. 位置的比较在 `map` 系：`map→base = (map→odom) ∘ (odom.pose)`，其中
   map→odom 的 yaw 用 `2·atan2(qz, qw)`。
5. 时间倒退（≤ 上一条 stamp）一律打断：相等是 `duplicate_timestamp`，小于是
   `timestamp_out_of_order`；两者都会清空 timer，只能从下一条重新起算。

### 3.5 边界检查逐条（17 项，全部 PASS）

`output/task1/boundary_checks.csv`，每条都在独立的 `ArrivalJudge` 上做：

| 号 | 改了什么 / 测什么 | 预期 | 实测（reason） |
|---|---|---|---|
| C01 | err 恰为 0.35 m | 允许进速度检查 | `accepted_start` |
| C02 | err = 0.350001 m | 拒绝 | `position_out_of_tolerance` |
| C03 | err = 0.349999 m | 允许 | `accepted_start` |
| C04 | 缺定位（err=None） | 拒绝 | `pose_missing` |
| C05 | 过期定位，age=301 ms | 拒绝 | `pose_stale` |
| C06 | 未来定位，age=−1 ms | 拒绝 | `pose_from_future` |
| C07 | 旧 run_id 的 status=3 | 忽略，不置成功 | `reject_result_old_run` → 样本 `no_verified_success` |
| C08 | 别的 goal_id 的 status=3 | 忽略 | `reject_result_other_goal` → `no_verified_success` |
| C09 | status=2（不是 3） | 不置成功 | `reject_result_not_success_status_2` → `no_verified_success` |
| C10 | result 时间早于 dispatch_ns | 拒绝 | `reject_result_before_dispatch` |
| C11 | 上一轮确认后重新派发新目标 | success=False、timer 清空 | success=False, timer=None → `no_verified_success` |
| C12 | 重新派发后旧目标的成功结果迟到 | 忽略 | `reject_result_other_goal` |
| C13 | 乱序时间戳（2500 在 3000 之后） | 清空计时 | `timestamp_out_of_order`, timer=None |
| C14 | 重复时间戳（同一条 2000 两次） | 清空计时 | `duplicate_timestamp`, timer=None |
| C15 | 采样间隔 60 ms > 50 ms | 不能延续，重起 | `gap_restart`, elapsed=0.0 |
| C16 | 累计恰为 2000.000 ms | 3900 ms 不确认，4000 ms 确认 | `mid_confirmed=False`，`confirmed_once` |
| C17 | 确认后再来 20 条合格样本 | 仍 1 次确认 | `n_confirms=1` |

C01/C02 就是任务书说的“恰为 0.35 m 与略超界”：实现是 `err_m > 0.35` 才拒绝，
所以等号算过；C16 的 `≥ 2.0 s` 同理。C13/C14 之后计时重新从下一条算起——断点后
必须重新积满 2 s。

### 3.6 三点合成派发：A 的迟到结果、B 未满两秒、C 正常停稳

全部是合成事件（`output/task1/synthetic_dispatch_log.csv`，168 条，样本步长 20 ms，
run `CLS-RUN-01`）。样本条件：err=0.12 m、v=0、|wz|=0、age=5 ms。

| t / s | 事件 | goal_id | 结果 |
|---:|---|---|---|
| 0.00 | 派发 A（station_1） | CLS-GOAL-0001 | success=False、timer=None、lock 清空 |
| 0.02 / 0.04 | 速度样本 | CLS-GOAL-0001 | `no_verified_success`（A 还没有成功结果） |
| 0.06 | 派发 B（station_2） | CLS-GOAL-0002 | 新目标号，A 的旧状态清空 |
| 0.07 | **A 的 status=3 迟到** | CLS-GOAL-0001 | `reject_result_other_goal`，不置成功 |
| 0.08 | 速度样本 | CLS-GOAL-0002 | `no_verified_success`（旧成功没串进来） |
| 0.10 | B 的 status=3 | CLS-GOAL-0002 | `success_armed` |
| 0.12 → 1.12 | B 的速度样本 | CLS-GOAL-0002 | `accepted_start` → 累计 **1000.0 ms** |
| 1.12 | **派发 C**（station_3） | CLS-GOAL-0003 | B 的 timer 被清空（**B 未满 2 s，不确认**） |
| 1.14 | C 的 status=3 | CLS-GOAL-0003 | `success_armed` |
| 1.16 → 3.16 | C 的速度样本 | CLS-GOAL-0003 | 1.16 s 起算，**3.16 s 累计 2000.0 ms → `confirmed_once`** |
| 3.18 → 3.30 | 确认后继续来样本 | CLS-GOAL-0003 | `already_confirmed_ignored`，不再确认 |

整个合成时间线只在 C 的 **3.16 s** 确认了一次（`synthetic_dispatch_summary.json`）。

---

## 4. 任务 2：阈值怎么定、怎么连续计时

### 4.1 阈值的取值与依据

| 参数 | 取值 | 依据（实测） |
|---|---:|---|
| `dist_max_m` | 0.35 m | 任务书固定；`≤` 含等号（C01/C02） |
| `v_stop_max_mps` | **0.05 m/s** | 静止样本（v=0 且 |wz|=0）3518 条，v、|wz| 的最大值都是 0；0.05 < v ≤ 0.15 的低速段最长 1.795 s（成功前）/1.438 s（成功后），不到 2 s。正常行驶 v 多在 0.16–0.25 m/s。 |
| `wz_stop_max_radps` | **0.05 rad/s** | 静止为 0；原地转向 37.516–38.031、38.241–38.608 s 的 |wz| 达 0.195，被阈值挡下（否则线速度很低会误判） |
| `max_gap_s` | **0.05 s** | odom 相邻 stamp 差最小 6.929、中位 10.492、最大 14.091 ms → 50 ms 可容 3 帧左右丢失 |
| `pose_ttl_s` | **0.30 s** | 每个 odom 点上 map→odom 的时龄：中位 49.834 ms、p99 98.925 ms、最大 100.656 ms → 0.30 s 约为最大值的 3 倍 |
| `hold_s` | 2.0 s | 任务书固定，“连续至少 2 秒” |

误判风险：若把 `v_stop_max` 放到 0.10 m/s，就会在车还在以 0.096 m/s 缓行时起算，
提前 0.66 s 确认（见第 6 节的单变量复测）。反过来，低于 0.05 m/s 的“真缓行”会
被当停稳——但实采的静止噪声恰为 0，所以我才敢把阈值压得这么低，并要求连续 2 s。
实采没有 ≥ 2 s 的 0.05–0.15 m/s 缓行段（最长 1.438 s），所以持续缓行只能拿
合成副本 T10 来对照（待补采）。

![阈值分布：平面速度与角速度](../images/02-threshold-distribution.png)

### 4.2 判定函数

源码在 `code/w5lib.py` 的 `ArrivalJudge.feed()`。每条速度样本（stamp_ns 唯一时钟）按下面
顺序判；任何一步失败都清空 `timer_start` / `last_qual`（被打断）：

```
if 已经 confirmed:                     state=CONFIRMED, reason=already_confirmed_ignored
elif 当前 run+goal 没有成功:            WAIT_SUCCESS, no_verified_success
elif stamp ≤ 上一条 stamp:              重复 → duplicate_timestamp；小 → timestamp_out_of_order
否则：
    取 stamp≤当前 的最新 map→odom：缺 → pose_missing；age<0 → pose_from_future
    age > 300ms → pose_stale；err > 0.35 → position_out_of_tolerance
    v > 0.05 → linear_speed_over_limit；|wz| > 0.05 → angular_speed_over_limit
    以上都过（合格样本）：
        上一条合格样本存在且 Δt ≤ 50 ms → elapsed = stamp − timer_start
        否则 → timer_start = stamp，elapsed = 0   (accepted_start / gap_restart)
        elapsed ≥ 2.0 s → confirmed=True，confirm_ns=stamp，state=CONFIRMED（一次锁死）
```

`decision_log.csv` 每行都带 `run_id, goal_id, map_id, point_name, source, stamp_ns,
v_mps, wz_radps, err_m, pose_age_ms, timer_start_ns, elapsed_ms, state, reason,
confirmed, confirm_ns`，共 7667 条（每条 odom 都判）。

### 4.3 真实流的结果

`reason` 计数（7667 条，`output/task2/summary.json`）：

| reason | 条数 | 说明 |
|---|---:|---|
| `no_verified_success` | 3318 | 成功事件（34.839 s）之前，不参与 |
| `linear_speed_over_limit` | 286 | 成功事件后: v>0.05 |
| `angular_speed_over_limit` | 105 | 成功事件后: |wz|>0.05 |
| `accepted_start` | 8 | 起算 / 断点后重新起算（共 8 次） |
| `accepted_continuing` | 283 | 合格、继续累计 |
| `confirmed_once` | **1** | i=4000，41.999333 s |
| `already_confirmed_ignored` | 3666 | 确认之后的所有消息，不再确认 |

成功事件后有 8 次 `accepted_start`，前 7 次都被打断：从 36.477 s 开始短暂尝试
7 次（20.8、95.1、63.0、189.0、482.9、105.0、20.9 ms，打断原因都是
`linear_speed_over_limit` 或 `angular_speed_over_limit`），第 8 次是 39.993527 s
起算并走满 2 s。完整明细 `output/task2/short_attempts.csv`。

确认前后三条（`decision_log.csv`）：

| i | rel_s | v | |wz| | err_m | age_ms | elapsed_ms | state | reason |
|---:|---:|---:|---:|---:|---:|---:|---|---|
| 3999 | 41.988280 | 0 | 0 | 0.074841 | 97.038 | **1994.753271** | ACCUMULATING | accepted_continuing |
| **4000** | **41.999333** | 0 | 0 | 0.074841 | 7.667 | **2005.806180** | **CONFIRMED** | **confirmed_once** |
| 4001 | 42.009275 | 0 | 0 | 0.074841 | 17.609 | — | CONFIRMED | already_confirmed_ignored |

### 4.4 手算首次满足 2 秒的时刻

```
timer_start  i=3809   stamp_ns=1797392896660603735   rel=39.993527 s
confirm      i=4000   stamp_ns=1797392898666409915   rel=41.999333 s
difference = 1797392898666409915 − 1797392896660603735
           = 2005806180 ns = 2.005806 s   (≥ 2.000000 s)

前一条 i=3999 stamp_ns=1797392898655357006  rel=41.988280 s
elapsed = 1797392898655357006 − 1797392896660603735 = 1994753271 ns = 1.994753 s  (< 2 s)
```

所以 i=3999 还不能确认（只差 5.247 ms 到 2 s）；下一条 i=4000 才首次满足。
确认那一条也复核了位置：err=0.074841 m ≤ 0.35，v=0、|wz|=0，定位时龄 7.667 ms。
（`output/task2/confirm_handcalc.txt` 是同一段文字。）

![判定放大：8 次起算，前 7 次被打断，第 8 次满 2 s](../images/03-decision-zoom.png)

### 4.5 交给 Week6 的确认记录

`output/task3/real_stream_confirm_record.json`：

```
run_id  = W5-RUN-01
goal_id = W5-GOAL-0001
map_id  = p3_map
confirm_ns = 1797392898666409915      (= 41.999333 s)
event_source = real_odom + real_tf_map_odom; success event = offline_field_record
```

严格晚于 confirm_ns 的第一、第二张原图是
**1797392898691284323**（42.024208 s）和 **1797392898804455831**（42.137379 s）；
确认后到录包结束共有 382 张图。

---

## 5. 任务 3：自建事件验证判定（测试副本，与实采分开）

所有场景都从“同一目标的真实实测记录（成功事件 34.839 s 起）”出发，
只改指定的记录；场景日志在 `output/task3/<场景>/decision_log.csv`，
汇总表是 `output/task3/expected_vs_actual.csv`（10 项 PASS）。

| 场景 | 改哪条记录 | 预期 | 实测 |
|---|---|---|---|
| T01 正常到达 | 无改动（真流） | 恰 1 次确认，i=4000，41.999333 s | **i=4000, 41.999333 s, 2005.806 ms, 1 次** |
| T02 位置超差 | i=3950（41.474380 s）err 0.074841 → **0.36** | 被 position 打断，重起后满 2 s | i=3950 `position_out_of_tolerance`；i=3951（41.484662 s）重起；**43.490161 s** 确认 |
| T03 速度中断 | i=3950 v 0 → **0.20** | 被速度打断，重起后满 2 s | i=3950 `linear_speed_over_limit`；i=3951 重起；**43.490161 s** 确认 |
| T04 采样断档 | 删 i=3950..3960 共 11 条（3949→3961 间隔 **126.1 ms**） | i=3961 gap_restart，重计 2 s | i=3961（41.589443 s）`gap_restart`；**43.595140 s** 确认 |
| T05 仅两条相隔很久 | 只留 i=3809 与 i=4000 两条（相距 2.006 s） | 不确认（第二条 gap_restart，elapsed=0） | **0 次确认**；第二条 `gap_restart`, elapsed=0 |
| T06 重复时间戳 | i=3950 后插入同 stamp 副本 | duplicate → 清计时 → 重满 2 s | `duplicate_timestamp`；i=3951 重起；**43.490161 s** |
| T07 倒序时间戳 | i=3950 后插 i=3930 的旧 stamp 记录 | out_of_order → 清计时 → 重满 2 s | `timestamp_out_of_order`；i=3951 重起；**43.490161 s** |
| T08 旧 goal 成功 | 派发 W5-GOAL-0002 后再送旧 goal 的 status=3 | 旧结果被忽略，新 goal 不 armed | `reject_result_other_goal`，success=False，**0 次确认** |
| T09 确认后继续来消息 | 无改动，看 i>4000 的 3666 条 | 仍只 1 次确认 | **n_confirms=1**；3666 条全部 `already_confirmed_ignored` |
| T10 缓行 vs 停稳 | i=3809..4100（39.994→43.049 s，292 条）v 改成 **0.06** | 缓行期间不得确认；恢复 v=0 后重满 2 s | 缓行段全部 `linear_speed_over_limit`，0 确认；i=4101（43.059282 s）重起；**45.064950 s** 确认 |

几条说明：

- **T02 的“位置超差”** 改的是 i=3950 那一条的 err（原值 0.074841，改 0.36 就 >0.35）。
  这一条原先在累计中（elapsed≈1.48 s），被打断后从下一条 i=3951 重起，到
  43.490161 s 才重新积满 2 s——中间多等了约 1.49 s，说明“重计后必须重新积满 2 s”。
- **T03 速度中断** 同一条改 v=0.20，打断原因换成了 `linear_speed_over_limit`；
  T06/T07 同一条后插重复/倒序记录后，结果也是从 i=3951 重新起算。三种改法
  的确认都落在 43.490161 s，恰是 i=3951 起 + 2 s 的第一个样本。
- **T04 断档** 删除 11 条后，i=3961（41.589443 s）的 `gap_restart` 是把本轮重新
  起算的点；确认推迟到 43.595140 s。
- **T05** 是任务书要的“仅有两条相隔很久的低速记录”：虽然两者都在 0.35 m 内、
  速度也都在阈值内，但第二条与第一条相差 2.006 s > 50 ms，`gap_restart` 使
  elapsed 归 0，**不确认**。
- **T08**：在 i=4001 的时刻派发新 goal 后，旧 goal 的 status=3 被
  `reject_result_other_goal` 忽略，success 一直 False，所以整段 3666 条都是
  `no_verified_success`，**0 确认**。
- **T10**：把 i=3809..4100 的 v 全部改成 0.06 m/s（真实速度都在 ≤0.05），
  292 条全部 `linear_speed_over_limit`，缓行 3.06 s 期间一次都不确认；
  43.059 s 起恢复 v=0 后，从 i=4101 重新起算，45.064950 s 才确认。
  这是**合成**的持续缓行对照；**实采没有 ≥2 s 的缓行段，待补采**（见 2.2）。
- “确认后继续来消息”除了 T09，也隐含在 T01/T02…里：确认后状态锁死，后面的
  `already_confirmed_ignored` 不会产生第二次确认。

![场景确认时刻对比](../images/04-scenarios-confirm-times.png)

---

## 6. 单变量复测：`v_stop_max` 0.10 → 0.05

初版我把停稳线设成 **0.10 m/s**（以为比正常车速 0.18–0.25 低一半就够）。跑出来
确认在 **41.337374 s**（i=3937），计时从 **39.332680 s** 开始——但那一刻
v=0.096 m/s，车还在动；从 39.333 到 40.15 的“累计”里混进了约 0.8 s 的减速过程，
比真正停稳早了 **0.66 s**。

查了实测分布（0.05 < v ≤ 0.15 的低速段有 3 段在成功事件之后，最长 1.438 s；
静止段全为 0）之后，只把 **`v_stop_max_mps` 从 0.10 改成 0.05**，其他参数
（dist 0.35、wz 0.05、hold 2.0、gap 0.05、ttl 0.30）和数据都不动：

| | 计时起点 | 起点 v | 确认时刻 | 累计 |
|---|---:|---:|---:|---:|
| before（v_stop_max=0.10） | 39.332680 s | 0.096 m/s | 41.337374 s（i=3937） | 2004.694 ms |
| after（v_stop_max=0.05） | 39.993527 s | 0.048 m/s | **41.999333 s（i=4000）** | 2005.806 ms |

前后结果分别在 `output/retest/before_vmax_0.10/` 和
`output/retest/after_vmax_0.05/`（各自的 `params.json`、`summary.json`、
`decision_log.csv`），对照在 `output/retest/comparison.json`。

![单变量复测：0.10 的提前确认 vs 0.05 的停稳确认](../images/06-retest-vmax.png)

---

## 7. 提交物与文件清单

| 路径 | 内容 |
|---|---|
| `code/w5lib.py` | `ArrivalJudge` 状态机、坐标合成 |
| `code/step1_extract.py` | 读 bag → `output/stream/{odom,map_odom,amcl_pose,images}.csv` |
| `code/step2_task2.py` | 阈值统计、真实流逐条判定 → `output/task2/` |
| `code/step3_task1.py` | Week4 核对、三点校验、字段表、17 项边界、A/B/C 合成 → `output/task1/` |
| `code/step4_task3.py` | T01–T10 场景副本 → `output/task3/` |
| `code/step5_retest.py` | 单变量复测 → `output/retest/` |
| `code/step6_figures.py` | `images/` 的 6 张图 |
| `code/step7_handoff.py` | Week6 确认记录、短计时明细 |
| `config/params_final.json` | 最终参数 |
| `config/week4_original/` | Week4 原件（未改） |
| `config/lab_a_three_points/` | 三点副本 |
| `config/p3_map/week5_stop_01.yaml` | 现场目标 |
| `output/task1/` | `week4_input_check.csv`、`three_points_validation.csv`、`event_fields.csv`、`boundary_checks.csv`、`synthetic_dispatch_log.csv`、`synthetic_dispatch_summary.json` |
| `output/task2/` | `eval_table.csv`、`decision_log.csv`（7667 条）、`threshold_stats.json`、`summary.json`、`confirm_handcalc.txt`、`short_attempts.csv` |
| `output/task3/` | `expected_vs_actual.csv`、`task3_summary.json`、`real_stream_confirm_record.json`、T01–T10 各目录的 `summary.json` + `decision_log.csv` |
| `output/retest/` | `README.json`、`comparison.json`、before / after 两目录 |
| `images/` | 6 张图（本报告的相对路径引用） |

**自查**：`output/task1/task1_summary.json` 的 11 + 14 + 17 项检查全过、合成只有
C 的 3.16 s 确认；`output/task2/summary.json` 的 `n_confirms = 1`；
`output/task3/task3_summary.json` 的 10 个场景全 PASS。所有“离线成功事件”都标了
`offline_field_record`，没有写成真实导航成功结果。
