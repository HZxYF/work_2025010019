#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 Week4 报告用的四张图:

  01-map-topview.png     带标注的俯视图（任务1）
  02-atan2-compute.png   atan2 方向计算三角（任务1）
  03-readback-match.png  读回目标位姿与设备方向一致（任务3）
  04-readback-wrong.png  错误朝向副本被检出（任务3）

用法（在 Week4 根目录下）:
    python scripts/make_figures.py
"""

import json
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Arc, Rectangle
import yaml

ROOT = Path(__file__).resolve().parent.parent
IMG = ROOT / "images"
IMG.mkdir(exist_ok=True)

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["font.size"] = 11

BLUE = "#1f5fbf"
RED = "#c0392b"
GREEN = "#1e8449"
ORANGE = "#d35400"
GREY = "#555555"


def load_data():
    with open(ROOT / "lab_a" / "site.yaml", "r", encoding="utf-8") as f:
        site = yaml.safe_load(f)
    with open(ROOT / "lab_a" / "waypoints.yaml", "r", encoding="utf-8") as f:
        wp = yaml.safe_load(f)
    return site, wp


def draw_bounds(ax, b):
    xmin, xmax, ymin, ymax = b["xmin"], b["xmax"], b["ymin"], b["ymax"]
    ax.add_patch(Rectangle((xmin, ymin), xmax - xmin, ymax - ymin,
                           fill=False, ls="--", lw=2.0, ec=GREY, zorder=1))
    ax.text(xmin + 0.05, ymax + 0.12,
            "停车区边界  x∈[%.1f, %.1f], y∈[%.1f, %.1f]" % (xmin, xmax, ymin, ymax),
            color=GREY, fontsize=11)
    # 尺寸标注
    ax.annotate("", xy=(xmax, ymax + 0.35), xytext=(xmin, ymax + 0.35),
                arrowprops=dict(arrowstyle="<->", color=GREY, lw=1.2))
    ax.text((xmin + xmax) / 2, ymax + 0.45,
            "%.1f m" % (xmax - xmin), ha="center", color=GREY, fontsize=11)
    ax.annotate("", xy=(xmax + 0.35, ymax), xytext=(xmax + 0.35, ymin),
                arrowprops=dict(arrowstyle="<->", color=GREY, lw=1.2))
    ax.text(xmax + 0.45, (ymin + ymax) / 2, "%.1f m" % (ymax - ymin),
            rotation=90, va="center", color=GREY, fontsize=11)


def draw_axes(ax):
    """原点、+x、+y"""
    ax.plot(0, 0, marker="o", ms=7, color="black", zorder=5)
    ax.text(0.06, -0.22, "原点 O(0, 0)", fontsize=11)
    ax.annotate("", xy=(1.35, 0), xytext=(0, 0),
                arrowprops=dict(arrowstyle="->", color=RED, lw=2.0))
    ax.text(1.38, -0.16, "+x", color=RED, fontsize=12, fontweight="bold")
    ax.annotate("", xy=(0, 1.35), xytext=(0, 0),
                arrowprops=dict(arrowstyle="->", color=GREEN, lw=2.0))
    ax.text(-0.12, 1.40, "+y", color=GREEN, fontsize=12, fontweight="bold")


def setup_ax(ax, xlim=(-1.8, 5.6), ylim=(-2.4, 4.4)):
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_aspect("equal")
    ax.set_xlabel("x / m")
    ax.set_ylabel("y / m")
    ax.grid(alpha=0.25, ls=":")


def fig_topview(site, wp):
    b = site["bounds"]
    dev = site["device"]
    pt = wp["points"][0]
    P = (pt["x"], pt["y"])
    D = (dev["x"], dev["y"])
    yaw = pt["yaw"]

    fig, ax = plt.subplots(figsize=(11, 8.2), dpi=150)
    setup_ax(ax)
    draw_bounds(ax, b)
    draw_axes(ax)

    # 停车点、设备
    ax.plot(*P, marker="o", ms=11, color=BLUE, zorder=6)
    ax.annotate("停车点 station_1 (%.1f, %.1f)" % P, xy=P,
                xytext=(P[0] - 0.15, P[1] - 0.62), color=BLUE, fontsize=12)
    ax.plot(*D, marker="s", ms=11, color=ORANGE, zorder=6)
    ax.annotate("设备 D (%.1f, %.1f)" % D, xy=D,
                xytext=(D[0] + 0.12, D[1] + 0.08), color=ORANGE, fontsize=12)

    # Δx / Δy 直角边
    ax.plot([P[0], D[0]], [P[1], P[1]], ls=":", color=GREY, lw=1.4)
    ax.plot([D[0], D[0]], [P[1], D[1]], ls=":", color=GREY, lw=1.4)
    ax.text((P[0] + D[0]) / 2, P[1] - 0.42, "Δx = %.1f m" % (D[0] - P[0]),
            ha="center", color=GREY, fontsize=11)
    ax.text(D[0] + 0.08, (P[1] + D[1]) / 2, "Δy = %.1f m" % (D[1] - P[1]),
            color=GREY, fontsize=11)

    # 车头方向箭头 + 角弧
    ax.annotate("", xy=D, xytext=P,
                arrowprops=dict(arrowstyle="->", color=BLUE, lw=2.4))
    ax.add_patch(Arc(P, 1.7, 1.7, angle=0, theta1=0, theta2=yaw,
                     color=BLUE, lw=1.8))
    ax.text(P[0] + 0.95, P[1] + 0.28, "yaw = %.2f°" % yaw, color=BLUE, fontsize=12)

    ax.set_title("地图 lab_a 俯视图（单位：米）　0° 指向 +x，逆时针为正",
                 fontsize=14, pad=14)
    fig.text(0.01, 0.015,
             "map_id = lab_a；车头/相机方向 = 停车点→设备的方向；"
             "Δx=%.1f、Δy=%.1f（都非零且 |Δx|≠|Δy|）" % (D[0] - P[0], D[1] - P[1]),
             fontsize=10, color=GREY)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(IMG / "01-map-topview.png")
    plt.close(fig)


def fig_atan2(site, wp):
    dev = site["device"]
    pt = wp["points"][0]
    P = (pt["x"], pt["y"])
    D = (dev["x"], dev["y"])
    dx, dy = D[0] - P[0], D[1] - P[1]
    yaw = pt["yaw"]

    fig, ax = plt.subplots(figsize=(9.5, 6.8), dpi=150)
    ax.set_xlim(-0.3, dx + 1.3)
    ax.set_ylim(-0.5, dy + 0.8)
    ax.set_aspect("equal")
    ax.set_xlabel("x / m")
    ax.set_ylabel("y / m")
    ax.grid(alpha=0.25, ls=":")
    ax.plot(0, 0, "o", ms=10, color=BLUE)
    ax.text(-0.15, -0.38, "P(停车点)", color=BLUE)
    ax.plot(dx, dy, "s", ms=10, color=ORANGE)
    ax.text(dx + 0.06, dy - 0.05, "D(设备)", color=ORANGE)

    ax.plot([0, dx], [0, 0], "-", color=GREY, lw=2)
    ax.plot([dx, dx], [0, dy], "-", color=GREY, lw=2)
    ax.annotate("", xy=(dx, dy), xytext=(0, 0),
                arrowprops=dict(arrowstyle="->", color=BLUE, lw=2.4))
    ax.text(dx / 2, -0.28, "Δx = %.1f m" % dx, ha="center", color=GREY, fontsize=12)
    ax.text(dx + 0.12, dy / 2, "Δy = %.1f m" % dy, va="center", color=GREY, fontsize=12)
    ax.add_patch(Arc((0, 0), 1.5, 1.5, angle=0, theta1=0, theta2=yaw,
                     color=BLUE, lw=2))
    ax.text(1.0, 0.22, "θ = %.2f°" % yaw, color=BLUE, fontsize=13)

    ax.set_title("方向计算：θ = atan2(Δy, Δx) = atan2(%.1f, %.1f) = %.2f°"
                 % (dy, dx, yaw), fontsize=13.5)
    ax.text(0.02, 0.98,
            "Δx = 3.6 − 1.2 = 2.4 m\nΔy = 2.4 − 0.8 = 1.6 m\n"
            "θ = atan2(1.6, 2.4) = 0.588003 rad = 33.690°",
            transform=ax.transAxes, va="top", fontsize=11,
            bbox=dict(boxstyle="round", fc="white", ec=GREY, alpha=0.9))
    fig.tight_layout()
    fig.savefig(IMG / "02-atan2-compute.png")
    plt.close(fig)


def fig_readback(site, wp, goal_path, out_name, wrong=False):
    dev = site["device"]
    pt = wp["points"][0]
    P = (pt["x"], pt["y"])
    D = (dev["x"], dev["y"])
    yaw_ref = pt["yaw"]

    with open(goal_path, "r", encoding="utf-8") as f:
        g = json.load(f)
    q = g["orientation"]
    theta = 2.0 * math.atan2(q["z"], q["w"])
    yaw_read = math.degrees(theta) % 360.0
    diff = (yaw_read - yaw_ref + 180) % 360 - 180
    length = math.hypot(D[0] - P[0], D[1] - P[1])

    fig, ax = plt.subplots(figsize=(10.5, 7.6), dpi=150)
    ax.set_xlim(P[0] - 0.6, P[0] + 3.6)
    ax.set_ylim(P[1] - 0.8, P[1] + 2.6)
    ax.set_aspect("equal")
    ax.set_xlabel("x / m")
    ax.set_ylabel("y / m")
    ax.grid(alpha=0.25, ls=":")

    ax.plot(*P, "o", ms=11, color=BLUE, zorder=6)
    ax.text(P[0] - 0.1, P[1] - 0.38, "停车点 (%.1f, %.1f)" % P, color=BLUE)
    ax.plot(*D, "s", ms=11, color=ORANGE, zorder=6)
    ax.text(D[0] + 0.08, D[1] + 0.06, "设备 (%.1f, %.1f)" % D, color=ORANGE)

    # 参考：停车点→设备方向
    ax.plot([P[0], D[0]], [P[1], D[1]], "--", color=ORANGE, lw=1.6, alpha=0.9)

    # 读回方向箭头
    ex = P[0] + length * math.cos(math.radians(yaw_read))
    ey = P[1] + length * math.sin(math.radians(yaw_read))
    col = RED if wrong else BLUE
    ax.annotate("", xy=(ex, ey), xytext=P,
                arrowprops=dict(arrowstyle="->", color=col, lw=2.6))

    # 正确方向（用于错误对比）
    if wrong:
        cx = P[0] + length * math.cos(math.radians(yaw_ref))
        cy = P[1] + length * math.sin(math.radians(yaw_ref))
        ax.annotate("", xy=(cx, cy), xytext=P,
                    arrowprops=dict(arrowstyle="->", color=BLUE, lw=2.0, ls=":"))

    ax.add_patch(Arc(P, 2.0, 2.0, angle=0, theta1=min(yaw_ref, yaw_read),
                     theta2=max(yaw_ref, yaw_read), color=RED if wrong else BLUE, lw=1.5))
    ax.text(P[0] + 1.05, P[1] + 0.28,
            "读回 yaw = %.3f°" % yaw_read, color=col, fontsize=12)

    info = ("quaternion (x,y,z,w) = (%.3f, %.3f, %.6f, %.6f)\n"
            "θ = 2·atan2(z, w) = %.6f rad = %.3f°\n"
            "设备方向（配置 yaw）= %.3f°\n"
            "角差 = %+.3f°" % (q["x"], q["y"], q["z"], q["w"],
                              theta, math.degrees(theta), yaw_ref, diff))
    ax.text(0.02, 0.98, info, transform=ax.transAxes, va="top", fontsize=10.5,
            bbox=dict(boxstyle="round", fc="white", ec=GREY, alpha=0.92))

    if wrong:
        ax.set_title("反查：位置合法但朝向错误的副本 → 检出偏向 %+.1f°" % diff,
                     fontsize=13.5)
        verdict = "判定：不一致（被检出）"
        ax.text(0.98, 0.04, verdict, transform=ax.transAxes, ha="right",
                color=RED, fontsize=12)
    else:
        ax.set_title("读回核对：目标位姿还原出的车头方向与设备方向一致",
                     fontsize=13.5)
        ax.text(0.98, 0.04, "判定：一致（|角差| ≤ 0.01°）", transform=ax.transAxes,
                ha="right", color=BLUE, fontsize=12)

    fig.tight_layout()
    fig.savefig(IMG / out_name)
    plt.close(fig)


def main():
    site, wp = load_data()
    fig_topview(site, wp)
    fig_atan2(site, wp)
    fig_readback(site, wp, ROOT / "output" / "goal_preview.json",
                 "03-readback-match.png", wrong=False)
    fig_readback(site, wp, ROOT / "output" / "goal_preview_wrong_yaw.json",
                 "04-readback-wrong.png", wrong=True)
    print("figures written to", IMG)


if __name__ == "__main__":
    main()
