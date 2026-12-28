# -*- coding: utf-8 -*-
"""Step 6: figures for the Week5 report (output to ../images/)."""
from __future__ import annotations

import csv
import json
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output"
IMG = ROOT / "images"
IMG.mkdir(exist_ok=True)

plt.rcParams["font.family"] = "Microsoft YaHei"
plt.rcParams["axes.unicode_minus"] = False

BLUE, ORANGE, RED, GREEN, GREY = "#1f5fbf", "#d35400", "#c0392b", "#1e8449", "#666666"


def load():
    rows = list(csv.DictReader((OUT / "task2" / "eval_table.csv").open(encoding="utf-8")))
    log = list(csv.DictReader((OUT / "task2" / "decision_log.csv").open(encoding="utf-8")))
    s = json.loads((OUT / "task2" / "threshold_stats.json").read_text(encoding="utf-8"))
    summ = json.loads((OUT / "task2" / "summary.json").read_text(encoding="utf-8"))
    return rows, log, s, summ


def arr(rows, k):
    return np.array([float(r[k]) if r[k] not in ("", None) else np.nan for r in rows])


def fig1(rows, summ):
    t = arr(rows, "rel_s"); v = arr(rows, "v_mps"); w = arr(rows, "wz_radps"); e = arr(rows, "err_m")
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(12.5, 6.6), sharex=True,
                                  gridspec_kw={"height_ratios": [1.1, 1.0]})
    a1.plot(t, v, lw=0.9, color=BLUE, label="v = hypot(vx,vy)  [m/s]")
    a1.plot(t, w, lw=0.7, color=ORANGE, alpha=0.8, label="|wz|  [rad/s]")
    a1.axhline(0.05, color=RED, ls="--", lw=1.2)
    a1.text(61, 0.07, "stop threshold 0.05", color=RED, fontsize=9)
    a1.set_ylim(-0.01, 0.42)
    a1.set_ylabel("speed / angular rate")
    a1.legend(loc="upper left", fontsize=9)
    a1.set_title("week5_stop.bag 实车时段：v、|wz|（阈值 0.05）与定位误差（目标 week5_stop_01）", fontsize=13)
    a1.grid(alpha=0.25, ls=":")

    a2.plot(t, e, lw=1.0, color=GREEN)
    a2.axhline(0.35, color=RED, ls="--", lw=1.2)
    a2.text(1, 0.42, "0.35 m", color=RED, fontsize=9)
    a2.set_yscale("log")
    a2.set_ylim(0.03, 8)
    a2.set_xlim(0, 80.5)
    a2.set_xlabel("bag 相对时间 / s（t=0 为 bag start）")
    a2.set_ylabel("定位误差 / m (log)")
    a2.grid(alpha=0.25, ls=":")

    sx = float(summ["success_event_rel_s"]); tx = float(summ["timer_start_rel_s"]); cx = float(summ["confirm_rel_s"])
    for a in (a1, a2):
        a.axvline(sx, color=GREY, ls="-.", lw=1.1)
        a.axvline(tx, color=BLUE, ls=":", lw=1.3)
        a.axvline(cx, color=RED, ls="-", lw=1.5)
    a2.annotate("offline success event\n%.3f s" % sx, xy=(sx, 0.5), xytext=(20, 2.5),
                arrowprops=dict(arrowstyle="->", color=GREY), fontsize=8, color=GREY)
    a2.annotate("timer start %.3f s" % tx, xy=(tx, 0.08), xytext=(43.5, 0.045),
                arrowprops=dict(arrowstyle="->", color=BLUE), fontsize=8, color=BLUE)
    a2.annotate("CONFIRM %.3f s" % cx, xy=(cx, 0.08), xytext=(55, 0.08),
                arrowprops=dict(arrowstyle="->", color=RED), fontsize=9, color=RED)
    a2.annotate("2nd stop, err 1.867 m > 0.35 -> not confirmed", xy=(75, 1.867), xytext=(43, 4.2),
                arrowprops=dict(arrowstyle="->", color=GREY), fontsize=8, color=GREY)

    fig.tight_layout()
    fig.savefig(IMG / "01-timeline-overview.png", dpi=150)
    plt.close(fig)


def fig2(rows, stats):
    v = arr(rows, "v_mps"); w = arr(rows, "wz_radps")
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(12.5, 4.3))
    a1.hist(v, bins=np.arange(0, 0.27, 0.005), color=BLUE)
    a1.axvline(0.05, color=RED, ls="--", lw=1.4)
    a1.text(0.053, 0.72, "v_stop_max = 0.05", transform=a1.get_xaxis_transform(), color=RED, fontsize=9)
    a1.set_yscale("log")
    a1.set_xlabel("v = hypot(vx,vy) / (m/s)")
    a1.set_ylabel("samples (log)")
    a1.set_title("平面速度分布：3518 条 (v=0,|wz|=0) 静止噪声全为 0")
    a1.grid(alpha=0.25, ls=":")
    a1.annotate("static: v=0\nexactly 0", xy=(0.002, 3000), xytext=(0.07, 2000),
                arrowprops=dict(arrowstyle="->"), fontsize=8)
    a1.annotate("slow 0.05<v<=0.15\nlongest 1.795 s", xy=(0.1, 100), xytext=(0.11, 600),
                arrowprops=dict(arrowstyle="->"), fontsize=8)

    a2.hist(w, bins=np.arange(0, 0.4, 0.01), color=ORANGE)
    a2.axvline(0.05, color=RED, ls="--", lw=1.4)
    a2.text(0.053, 0.72, "wz_stop_max = 0.05", transform=a2.get_xaxis_transform(), color=RED, fontsize=9)
    a2.set_yscale("log")
    a2.set_xlabel("|wz| / (rad/s)")
    a2.set_ylabel("samples (log)")
    a2.set_title("角速度分布：原地转向段 |wz| 达 0.195，被阈值拦下")
    a2.grid(alpha=0.25, ls=":")
    fig.tight_layout()
    fig.savefig(IMG / "02-threshold-distribution.png", dpi=150)
    plt.close(fig)


def fig3(rows, log, summ):
    sel = [i for i, r in enumerate(rows) if 34.5 <= float(r["rel_s"]) <= 42.6]
    t = arr([rows[i] for i in sel], "rel_s")
    v = arr([rows[i] for i in sel], "v_mps")
    w = arr([rows[i] for i in sel], "wz_radps")
    e = arr([rows[i] for i in sel], "err_m")
    el = np.array([float(log[i]["elapsed_ms"]) if log[i]["state"] in ("ACCUMULATING", "CONFIRMED") and log[i]["reason"] != "confirmed_once" else 0.0 for i in sel])
    # for confirmed record show its elapsed too
    el = np.array([float(log[i]["elapsed_ms"]) if log[i]["accepted"] == "True" or log[i]["state"] == "CONFIRMED" else 0.0 for i in sel])

    fig, (a1, a2, a3) = plt.subplots(3, 1, figsize=(12.5, 7.6), sharex=True,
                                      gridspec_kw={"height_ratios": [1.1, 0.9, 0.9]})
    a1.plot(t, v, color=BLUE, lw=1.0, label="v [m/s]")
    a1.plot(t, w, color=ORANGE, lw=0.8, label="|wz| [rad/s]")
    a1.axhline(0.05, color=RED, ls="--", lw=1.2)
    a1.set_ylim(-0.01, 0.22)
    a1.set_ylabel("speed / |wz|")
    a1.legend(loc="upper right", fontsize=8)
    a1.grid(alpha=0.25, ls=":")
    a1.set_title("到达判定放大：34.84 s 成功事件 → 7 次短计时被打断 → 39.994 s 起连续累计 → 41.999 s 确认", fontsize=12)

    a2.plot(t, e, color=GREEN, lw=1.0)
    a2.axhline(0.35, color=RED, ls="--", lw=1.2)
    a2.set_ylabel("err / m")
    a2.set_ylim(0, 0.4)
    a2.grid(alpha=0.25, ls=":")

    a3.plot(t, el, color=BLUE, lw=1.3)
    a3.axhline(2000, color=RED, ls="--", lw=1.2)
    a3.set_ylabel("elapsed / ms")
    a3.set_ylim(-50, 2200)
    a3.set_xlabel("bag 相对时间 / s")
    a3.grid(alpha=0.25, ls=":")
    for a in (a1, a2, a3):
        a.axvline(float(summ["success_event_rel_s"]), color=GREY, ls="-.", lw=1.0)
        a.axvline(float(summ["timer_start_rel_s"]), color=BLUE, ls=":", lw=1.2)
        a.axvline(float(summ["confirm_rel_s"]), color=RED, lw=1.5)
    a3.annotate("confirm  41.999333 s\nelapsed 2005.806 ms", xy=(41.999333, 2005.806),
                xytext=(39.25, 1450), arrowprops=dict(arrowstyle="->", color=RED), fontsize=8.5, color=RED)
    a3.annotate("prev 41.988280 s\nelapsed 1994.753 ms", xy=(41.98828, 1994.753),
                xytext=(41.0, 600), arrowprops=dict(arrowstyle="->"), fontsize=8)
    a1.set_xlim(34.5, 42.6)
    fig.tight_layout()
    fig.savefig(IMG / "03-decision-zoom.png", dpi=150)
    plt.close(fig)


def fig4():
    tab = list(csv.DictReader((OUT / "task3" / "expected_vs_actual.csv").open(encoding="utf-8")))
    names = {"T01_normal": "T01 normal", "T02_position_out": "T02 position out",
             "T03_speed_interrupt": "T03 speed interrupt", "T04_sample_gap": "T04 sample gap",
             "T06_duplicate_stamp": "T06 duplicate", "T07_out_of_order": "T07 out-of-order",
             "T10_creep_vs_stop": "T10 creep vs stop"}
    sel = [t for t in tab if t["scenario"] in names]
    vals = [41.999333] + [float(t["actual"].split("rel=")[1].split(" s")[0]) for t in sel[1:]]
    labels = [names[t["scenario"]] for t in sel]
    fig, ax = plt.subplots(figsize=(11, 4.4))
    y = np.arange(len(labels))
    bars = ax.barh(y, vals, color=[GREEN] + [BLUE] * (len(labels) - 1))
    ax.set_yticks(y); ax.set_yticklabels(labels, fontsize=9)
    ax.invert_yaxis()
    for i, val in enumerate(vals):
        ax.text(val + 0.1, i, "%.3f s" % val, va="center", fontsize=8.5)
    ax.set_xlim(0, 49)
    ax.set_xlabel("确认时刻 / bag 相对秒（无确认的两个场景未画）")
    ax.set_title("Task3 场景：改动后确认时刻（T01 正常 41.999 s；T05 两条远隔记录、T08 旧 goal 成功 → 0 次确认）", fontsize=11)
    ax.grid(axis="x", alpha=0.25, ls=":")
    fig.tight_layout()
    fig.savefig(IMG / "04-scenarios-confirm-times.png", dpi=150)
    plt.close(fig)


def fig5():
    import yaml
    wp = yaml.safe_load((ROOT / "config" / "lab_a_three_points" / "waypoints.yaml").read_text(encoding="utf-8"))
    site = yaml.safe_load((ROOT / "config" / "lab_a_three_points" / "site.yaml").read_text(encoding="utf-8"))
    b = site["bounds"]; dev = site["device"]
    fig, ax = plt.subplots(figsize=(8.6, 7.0))
    ax.add_patch(plt.Rectangle((b["xmin"], b["ymin"]), b["xmax"] - b["xmin"], b["ymax"] - b["ymin"],
                               fill=False, ls="--", lw=1.6, ec=GREY))
    ax.plot(dev["x"], dev["y"], "s", color=ORANGE, ms=10)
    ax.text(dev["x"] + 0.08, dev["y"] + 0.12, "device D (3.6, 2.4)", color=ORANGE, fontsize=10)
    cols = ["#1f5fbf", "#1e8449", "#8e44ad"]
    for i, p in enumerate(wp["points"]):
        ax.plot(p["x"], p["y"], "o", color=cols[i], ms=9)
        ax.annotate("", xy=(dev["x"], dev["y"]), xytext=(p["x"], p["y"]),
                    arrowprops=dict(arrowstyle="->", color=cols[i], lw=1.4, alpha=0.7))
        ax.text(p["x"] + 0.08, p["y"] - 0.22, "%s (%.1f, %.1f)\nyaw %.2f°" %
                (p["name"], p["x"], p["y"], p["yaw"]), fontsize=9, color=cols[i])
    ax.set_xlim(-1.35, 4.95); ax.set_ylim(-1.85, 3.8)
    ax.set_aspect("equal")
    ax.grid(alpha=0.25, ls=":")
    ax.set_xlabel("x / m"); ax.set_ylabel("y / m")
    ax.set_title("Task1：Week4 单点原件 + 新增 station_2 / station_3（箭头为各自朝向 atan2，副本，不改变原文件）", fontsize=10.5)
    fig.tight_layout()
    fig.savefig(IMG / "05-three-points-map.png", dpi=150)
    plt.close(fig)


def fig6(rows):
    sel = [i for i, r in enumerate(rows) if 39.2 <= float(r["rel_s"]) <= 42.2]
    t = arr([rows[i] for i in sel], "rel_s"); v = arr([rows[i] for i in sel], "v_mps")
    before = json.loads((OUT / "retest" / "before_vmax_0.10" / "summary.json").read_text(encoding="utf-8"))
    after = json.loads((OUT / "retest" / "after_vmax_0.05" / "summary.json").read_text(encoding="utf-8"))
    fig, ax = plt.subplots(figsize=(12.5, 4.3))
    ax.plot(t, v, color=BLUE, lw=1.2, label="v [m/s]")
    ax.axhline(0.10, color=RED, ls="--", lw=1.2, label="before: v_stop_max = 0.10")
    ax.axhline(0.05, color=GREEN, ls="--", lw=1.2, label="after: v_stop_max = 0.05")
    ax.axvspan(before["timer_start_rel_s"], before["confirm_rel_s"], color=RED, alpha=0.08)
    ax.axvspan(after["timer_start_rel_s"], after["confirm_rel_s"], color=GREEN, alpha=0.08)
    ax.axvline(before["confirm_rel_s"], color=RED, lw=1.4)
    ax.axvline(after["confirm_rel_s"], color=GREEN, lw=1.4)
    ax.annotate("before confirm %.3f s\n(started at v=0.096 m/s)" % before["confirm_rel_s"],
                xy=(before["confirm_rel_s"], 0.02), xytext=(39.33, 0.14),
                arrowprops=dict(arrowstyle="->", color=RED), color=RED, fontsize=8.5)
    ax.annotate("after confirm %.3f s\n(started at v=0.048 m/s)" % after["confirm_rel_s"],
                xy=(after["confirm_rel_s"], 0.02), xytext=(40.55, 0.178),
                arrowprops=dict(arrowstyle="->", color=GREEN), color=GREEN, fontsize=8.5)
    ax.set_xlim(39.2, 42.2); ax.set_ylim(-0.005, 0.21)
    ax.set_xlabel("bag 相对时间 / s"); ax.set_ylabel("v [m/s]")
    ax.set_title("单变量复测：只把 v_stop_max 从 0.10 改为 0.05，确认从 41.337 s 推迟到 41.999 s（其他参数/数据完全相同）", fontsize=11)
    ax.legend(fontsize=8)
    ax.grid(alpha=0.25, ls=":")
    fig.tight_layout()
    fig.savefig(IMG / "06-retest-vmax.png", dpi=150)
    plt.close(fig)


def main():
    rows, log, stats, summ = load()
    fig1(rows, summ)
    fig2(rows, stats)
    fig3(rows, log, summ)
    fig4()
    fig5()
    fig6(rows)
    print("figures written:", [p.name for p in sorted(IMG.glob("*.png"))])


if __name__ == "__main__":
    main()
