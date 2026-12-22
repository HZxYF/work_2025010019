#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""任务 3：对通过校验的点导出目标位姿 goal_preview.json

用法（在 Week4 根目录下）:
    python scripts/export_goal.py
    python scripts/export_goal.py --waypoints errors/wrong_yaw_waypoints.yaml \
                                   --out output/goal_preview_wrong_yaw.json

顶层字段：name, frame_id, position, orientation
    position    : {x, y, z}，z 恒为 0（map 平面）
    orientation : {x, y, z, w}，纯偏航 quaternion：(0, 0, sin(θ/2), cos(θ/2))
"""

import argparse
import json
import math
import sys
from collections import OrderedDict
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent

sys.path.insert(0, str(Path(__file__).resolve().parent))
from validate_config import validate  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--site", default=str(ROOT / "lab_a" / "site.yaml"))
    ap.add_argument("--waypoints", default=str(ROOT / "lab_a" / "waypoints.yaml"))
    ap.add_argument("--out", default=str(ROOT / "output" / "goal_preview.json"))
    args = ap.parse_args()

    # 导出前先过一遍校验：没通过的点不导出
    rep = validate(args.site, args.waypoints)
    print(rep.render("校验（导出前）"))
    if not rep.ok:
        print("校验未通过，不导出。")
        sys.exit(1)

    with open(args.waypoints, "r", encoding="utf-8") as f:
        wp = yaml.safe_load(f)
    with open(args.site, "r", encoding="utf-8") as f:
        site = yaml.safe_load(f)

    pt = wp["points"][0]
    name = pt["name"]
    x, y = float(pt["x"]), float(pt["y"])
    yaw_deg = float(pt["yaw"])

    theta = math.radians(yaw_deg)          # 角度 -> 弧度
    qz = math.sin(theta / 2.0)              # 纯偏航四元数 z 分量
    qw = math.cos(theta / 2.0)              # w 分量

    goal = OrderedDict([
        ("name", name),
        ("frame_id", wp["frame"]),
        ("position", OrderedDict([("x", x), ("y", y), ("z", 0.0)])),
        ("orientation", OrderedDict([("x", 0.0), ("y", 0.0),
                                      ("z", qz), ("w", qw)])),
    ])

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(goal, f, ensure_ascii=False, indent=2)
        f.write("\n")

    print()
    print("=== 导出 ===")
    print("name        : %s" % name)
    print("frame_id    : %s" % wp["frame"])
    print("position    : x=%.3f, y=%.3f, z=0.0" % (x, y))
    print("yaw(deg)    : %.3f" % yaw_deg)
    print("θ(rad)      : %.6f" % theta)
    print("cos(θ/2) w  : %.6f" % qw)
    print("sin(θ/2) z  : %.6f" % qz)
    print("check z²+w² : %.12f" % (qz * qz + qw * qw))
    print("已写入: %s" % out_path)


if __name__ == "__main__":
    main()
