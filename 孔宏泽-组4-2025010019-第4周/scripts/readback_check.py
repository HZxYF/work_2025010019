#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""任务 3：读回目标位姿，反查车头方向

用法（在 Week4 根目录下）:
    python scripts/readback_check.py

做四件事:
  1. 读 goal_preview.json，用 θ = 2·atan2(z, w) 从四元数还原纯偏航
  2. 弧度转度，折算到 [0,360)
  3. 和 waypoints.yaml 记录的 yaw、以及"设备方向"比较，角差按整圈折算
  4. 对一份"位置合法但朝向错误"的副本做同样的检查，看能不能发现偏向

角差折算:  d = (a - b + 180) mod 360 - 180   ->  结果落在 [-180, 180)
"""

import json
import math
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
TOL_DEG = 0.01          # 判定"一致"的容差（度）


def wrap180(a):
    """把角度差折算到 [-180, 180)。"""
    return (a + 180.0) % 360.0 - 180.0


def read_goal(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def analyse(goal_path, expected_yaw_deg, device_dir_deg):
    g = read_goal(goal_path)
    q = g["orientation"]
    qz, qw = float(q["z"]), float(q["w"])

    theta = 2.0 * math.atan2(qz, qw)        # 弧度
    yaw_deg = math.degrees(theta)
    yaw_norm = yaw_deg % 360.0

    norm = qz * qz + qw * qw
    d_ref = wrap180(yaw_norm - expected_yaw_deg)   # 和配置记录的 yaw 比
    d_dev = wrap180(yaw_norm - device_dir_deg)     # 和"停车点->设备"方向比

    print("文件        : %s" % goal_path)
    print("  name      : %s" % g.get("name"))
    print("  frame_id  : %s" % g.get("frame_id"))
    p = g["position"]
    print("  position  : (%.3f, %.3f, %.3f)" % (p["x"], p["y"], p["z"]))
    print("  orientation: x=%.6f y=%.6f z=%.6f w=%.6f"
          % (q["x"], q["y"], q["z"], q["w"]))
    print("  四元数模长 (z²+w²) = %.12f" % norm)
    print("  读回 θ  = 2·atan2(z, w) = %.6f rad = %.3f°" % (theta, yaw_deg))
    print("  折算到 [0,360) 后 = %.3f°" % yaw_norm)
    print("  与配置 yaw(%.3f°)的角差   = %+.3f°" % (expected_yaw_deg, d_ref))
    print("  与设备方向(%.3f°)的角差   = %+.3f°" % (device_dir_deg, d_dev))

    ok = abs(d_dev) <= TOL_DEG
    print("  结论: %s" % ("一致（|角差| <= %.2f°）" % TOL_DEG if ok
                         else "★ 发现偏向：与设备方向相差 %.3f°，超出容差 %.2f°"
                              % (abs(d_dev), TOL_DEG)))
    return ok, d_dev


def main():
    with open(ROOT / "lab_a" / "waypoints.yaml", "r", encoding="utf-8") as f:
        wp = yaml.safe_load(f)
    with open(ROOT / "lab_a" / "site.yaml", "r", encoding="utf-8") as f:
        site = yaml.safe_load(f)

    pt = wp["points"][0]
    expect_yaw = float(pt["yaw"])
    dev = site["device"]
    device_dir = math.degrees(math.atan2(dev["y"] - pt["y"], dev["x"] - pt["x"]))

    print("=" * 70)
    print("读回核对（正确目标）")
    print("=" * 70)
    print("配置记录的 yaw                : %.3f°" % expect_yaw)
    print("设备方向 atan2(Δy, Δx)       : %.3f°" % device_dir)
    print("两处的差（should be 0）      : %+.6f°" % wrap180(expect_yaw - device_dir))
    print()
    ok1, _ = analyse(ROOT / "output" / "goal_preview.json", expect_yaw, device_dir)

    print()
    print("=" * 70)
    print("读回核对（朝向错误的副本）")
    print("=" * 70)
    wrong = ROOT / "output" / "goal_preview_wrong_yaw.json"
    if wrong.exists():
        ok2, d2 = analyse(wrong, expect_yaw, device_dir)
    else:
        print("  副本不存在: %s" % wrong)
        ok2, d2 = None, None

    print()
    print("=" * 70)
    print("总结: 正确目标 %s；错误副本 %s"
          % ("通过" if ok1 else "未通过",
             ("被检出，偏 %.3f°" % d2) if (ok2 is False) else
             ("通过" if ok2 else "未做")))


if __name__ == "__main__":
    main()
