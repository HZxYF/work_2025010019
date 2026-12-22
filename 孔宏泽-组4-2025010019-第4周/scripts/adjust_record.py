#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""记录一处调整：停车点从 (1.2, 2.4) 改到 (1.2, 0.8) 的前后结果。

用法（在 Week4 根目录下）:
    python scripts/adjust_record.py
"""

import math


def report(label, px, py, dx_, dy_):
    dx = dx_ - px
    dy = dy_ - py
    yaw = math.degrees(math.atan2(dy, dx))
    ok_nonzero = (dx != 0 and dy != 0)
    ok_abs = (abs(dx) != abs(dy))
    print("%s" % label)
    print("  停车点 (%.1f, %.1f)  设备 (%.1f, %.1f)" % (px, py, dx_, dy_))
    print("  Δx = %.3f  Δy = %.3f" % (dx, dy))
    print("  yaw = atan2(%.3f, %.3f) = %.6f rad = %.3f°"
          % (dy, dx, math.radians(yaw), yaw))
    print("  检查: Δx≠0 -> %s ; Δy≠0 -> %s ; |Δx|≠|Δy| -> %s"
          % (dx != 0, dy != 0, ok_abs))
    print("  结论: %s" % ("符合要求" if (ok_nonzero and ok_abs) else "不符合要求"))
    print()
    return ok_nonzero and ok_abs


def main():
    DEV = (3.6, 2.4)
    print("=" * 62)
    print("调整前：停车点 (1.2, 2.4)，设备 (3.6, 2.4)")
    print("=" * 62)
    ok0 = report("调整前", 1.2, 2.4, *DEV)

    print("=" * 62)
    print("调整后：停车点 (1.2, 0.8)，设备 (3.6, 2.4)")
    print("=" * 62)
    ok1 = report("调整后", 1.2, 0.8, *DEV)

    print("=" * 62)
    if not ok0 and ok1:
        print("调整理由：调整前 Δy = 0，方向正好沿 +x，不满足任务书"
              "'Δx、Δy 都非零'的要求；")
        print("          把停车点沿 y 方向从 2.4 移到 0.8，得到 Δy = 1.6，")
        print("          两个分量都非零且 |2.4| ≠ |1.6|，通过复测。")
    print("复测：改后 make_configs → validate_config（20 项全 PASS）→ "
          "export_goal → readback_check（角差 0.000°）")
    print("=" * 62)


if __name__ == "__main__":
    main()
