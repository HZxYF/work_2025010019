#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""任务 1：计算车头朝向并生成场地配置。

用法（在 Week4 根目录下）:
    python scripts/make_configs.py

做的事:
    1. 读停车点 P 和设备点 D，算 Δx、Δy
    2. 用 atan2(Δy, Δx) 求车头方向，转成度
    3. 生成 lab_a/site.yaml 和 lab_a/waypoints.yaml

约定: map 平面里 0° 指向 +x，逆时针为正；相机朝车头安装，
      所以车头方向就是停车点指向设备点的方向。
"""

import math
from pathlib import Path

import yaml

# ---------- 场地参数（对应手绘俯视图） ----------
MAP_ID = "lab_a"

BOUNDS = {"xmin": -1.0, "xmax": 4.5, "ymin": -1.5, "ymax": 3.5}

PARKING = {"name": "station_1", "x": 1.2, "y": 0.8}
DEVICE = {"x": 3.6, "y": 2.4}


def heading(parking, device):
    """返回 (dx, dy, yaw_deg)。"""
    dx = device["x"] - parking["x"]
    dy = device["y"] - parking["y"]
    yaw_deg = math.degrees(math.atan2(dy, dx))
    return dx, dy, yaw_deg


def main():
    dx, dy, yaw_deg = heading(PARKING, DEVICE)

    print("=== 方向计算 ===")
    print("停车点 P : (%.3f, %.3f)" % (PARKING["x"], PARKING["y"]))
    print("设备点 D : (%.3f, %.3f)" % (DEVICE["x"], DEVICE["y"]))
    print("Δx = D.x - P.x = %.3f - %.3f = %.3f m" % (DEVICE["x"], PARKING["x"], dx))
    print("Δy = D.y - P.y = %.3f - %.3f = %.3f m" % (DEVICE["y"], PARKING["y"], dy))
    print("θ = atan2(Δy, Δx) = atan2(%.3f, %.3f) = %.6f rad" % (dy, dx, math.radians(yaw_deg)))
    print("θ = %.3f°" % yaw_deg)
    print()
    print("两个分量检查: Δx≠0: %s, Δy≠0: %s, |Δx|≠|Δy|: %s"
          % (dx != 0, dy != 0, abs(dx) != abs(dy)))

    yaw_deg_rounded = round(yaw_deg, 3)

    root = Path(__file__).resolve().parent.parent
    out_dir = root / MAP_ID
    out_dir.mkdir(parents=True, exist_ok=True)

    site = {
        "map_id": MAP_ID,
        "bounds": BOUNDS,
        "device": DEVICE,
    }
    waypoints = {
        "frame": "map",
        "points": [
            {
                "name": PARKING["name"],
                "x": PARKING["x"],
                "y": PARKING["y"],
                "yaw": yaw_deg_rounded,
            }
        ],
    }

    site_path = out_dir / "site.yaml"
    wp_path = out_dir / "waypoints.yaml"

    with open(site_path, "w", encoding="utf-8") as f:
        yaml.safe_dump(site, f, sort_keys=False, allow_unicode=True)
    with open(wp_path, "w", encoding="utf-8") as f:
        yaml.safe_dump(waypoints, f, sort_keys=False, allow_unicode=True)

    print()
    print("已写入:")
    print("  " + str(site_path))
    print("  " + str(wp_path))


if __name__ == "__main__":
    main()
