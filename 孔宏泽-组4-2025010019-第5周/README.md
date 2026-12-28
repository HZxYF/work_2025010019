# 第 5 周：判断到达与连续停稳

孔宏泽 · 组 4 · 2025010019 · 基于小车的定点巡检与拍照

完整报告：[`doc/team_孔宏泽_week5_final.md`](doc/team_孔宏泽_week5_final.md)

## 现场单点结果（直接看这里）

| 项 | 值 |
|---|---|
| 地图 / 坐标系 / 目标 | `p3_map` / `map` / `week5_stop_01` |
| 目标 (x, y, yaw) | −5.322054696 m, 12.450762265 m, 89.353505° |
| run_id / goal_id | `W5-RUN-01` / `W5-GOAL-0001` |
| 离线成功事件 | rel 34.839059 s，stamp_ns 1797392891506135282，err 0.349067 m（`offline_field_record`） |
| 计时起点 | rel 39.993527 s，i=3809，stamp_ns 1797392896660603735 |
| **确认时刻** | rel **41.999333 s**，i=4000，**stamp_ns 1797392898666409915** |
| 累计 | 2005.806 ms（前一条 41.988280 s 只有 1994.753 ms） |
| 确认数 | 整段真实流 **1 次**；确认后 3666 条 `already_confirmed_ignored` |
| Week6 的两张图 | 42.024208 s（1797392898691284323）、42.137379 s（1797392898804455831），严格晚于 confirm_ns |

参数：`dist_max 0.35 m / v_stop 0.05 m/s / wz_stop 0.05 rad/s / hold 2.0 s / max_gap 0.05 s / pose_ttl 0.30 s`。

## 目录

```
code/                 step1..step7 的脚本 + w5lib.py（ArrivalJudge 状态机）
config/               week4_original（Week4 原件）、lab_a_three_points（三点副本）、p3_map（现场目标）、params_final.json
output/stream/        odom.csv / map_odom.csv / amcl_pose.csv / images.csv / stream_summary.json
output/task1/         week4_input_check.csv、three_points_validation.csv、event_fields.csv、boundary_checks.csv、synthetic_dispatch_log.csv
output/task2/         eval_table.csv、decision_log.csv、threshold_stats.json、summary.json、confirm_handcalc.txt、short_attempts.csv
output/task3/         expected_vs_actual.csv、task3_summary.json、real_stream_confirm_record.json、T01..T10 各目录
output/retest/        before_vmax_0.10/ 与 after_vmax_0.05/，comparison.json、README.json
doc/                  team_孔宏泽_week5_final.md（+ draft）
images/               6 张图
```

## 原始录包（不入 Git）

- 文件名：`week5_stop.bag`（417,230,621 字节，397.9 MiB，80.491 s，18977 条消息）
- 保留在组内共享位置；本地放在 `C:\Users\18747\Documents\week5-task\week5_stop.bag`
- 使用时段：整段（相对 bag start 0.004 → 80.491 s）；判定从成功事件 34.839 s 之后开始用
- 放进上面的路径后，或设环境变量 `WEEK5_BAG`，运行 `python code/step1_extract.py` 即可

## 复现

Python 3 + `rosbags` 0.11.11（读 ROS1 bag），`pyyaml`、`matplotlib`、`numpy`。在 Week5 目录下：

```powershell
python code/step1_extract.py <path>\week5_stop.bag
python code/step2_task2.py
python code/step3_task1.py
python code/step4_task3.py
python code/step5_retest.py
python code/step6_figures.py
python code/step7_handoff.py
```

## 核对入口

- 真实流逐条日志：`output/task2/decision_log.csv`（7667 条，含 run_id/goal_id/map_id/stamp_ns/err/v/wz/timer_start/elapsed/state/reason）
- 手算 2 s：`output/task2/confirm_handcalc.txt`
- 边界 17 项：`output/task1/boundary_checks.csv`
- 场景预期 vs 实测：`output/task3/expected_vs_actual.csv`
- 单变量复测：`output/retest/comparison.json`
- 交 Week6：`output/task3/real_stream_confirm_record.json`
