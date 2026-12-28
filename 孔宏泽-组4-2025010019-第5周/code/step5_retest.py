# -*- coding: utf-8 -*-
"""Step 5: one-variable retest, before (v_stop_max=0.10) vs after (0.05).

Only v_stop_max changes; every other parameter / the stream is identical.
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))

from w5lib import (OUTPUT, read_csv, read_json, load_params, load_target,
                   ArrivalJudge, write_csv, write_json)

RUN_ID = "W5-RUN-01"
GOAL_ID = "W5-GOAL-0001"
MAP_ID = "p3_map"
POINT_NAME = "week5_stop_01"


def base_rows():
    rows = read_csv(OUTPUT / "task2" / "eval_table.csv")
    s = int(read_json(OUTPUT / "task2" / "threshold_stats.json")["first_err_le_0.35_i"])
    out = []
    for r in rows[s:]:
        out.append({"i": int(r["i"]), "stamp_ns": int(r["stamp_ns"]), "rel_s": float(r["rel_s"]),
                    "v": float(r["v_mps"]), "wz": float(r["wz_radps"]),
                    "err": float(r["err_m"]), "age_ms": float(r["pose_age_ms"])})
    return out


def run(p, rows, t0, tx, ty):
    j = ArrivalJudge(p)
    j.dispatch(t0, RUN_ID, GOAL_ID, MAP_ID, POINT_NAME, tx, ty)
    logs = []
    armed = False
    for r in rows:
        if not armed:
            ok, why = j.action_result(r["stamp_ns"], RUN_ID, GOAL_ID, 3)
            assert ok, why
            armed = True
        rec = j.feed(r["stamp_ns"], r["v"], r["wz"], r["err"], r["age_ms"] * 1e6)
        rec["i"] = r["i"]; rec["rel_s"] = r["rel_s"]; rec["stamp_ns"] = r["stamp_ns"]
        logs.append(rec)
    return j, logs


def main():
    root = OUTPUT / "retest"
    base = base_rows()
    t0 = read_json(OUTPUT / "stream" / "stream_summary.json")["bag"]["start_ns"]
    tgt = load_target()
    tx, ty = tgt["x"], tgt["y"]
    final = load_params()
    before = dict(final); before["v_stop_max_mps"] = 0.10

    write_json(root / "README.json", {
        "single_variable": "v_stop_max_mps",
        "before_value": 0.10, "after_value": 0.05,
        "what_is_identical": ["stream", "run_id", "goal_id", "dist_max_m 0.35", "wz_stop_max 0.05",
                               "hold_s 2.0", "max_gap_s 0.05", "pose_ttl_s 0.30"],
        "reason": "第一版把停稳线设成 0.10 m/s（约为正常速度 0.18-0.25 的一半）；"
                  "实测减速段 v 在 0.05-0.10 m/s 还持续了约 0.5 s，"
                  "0.10 会让计时从车还在动时就开始，提前确认。"
                  "0.05 来自静止=0 的噪声和 0.05<v<=0.15 低速段的分布。",
    })

    results = {}
    for name, p in (("before_vmax_0.10", before), ("after_vmax_0.05", final)):
        d = root / name
        d.mkdir(parents=True, exist_ok=True)
        j, logs = run(p, base, t0, tx, ty)
        conf = [r for r in logs if r["reason"] == "confirmed_once"]
        c = conf[0] if conf else None
        write_csv(d / "decision_log.csv", logs)
        write_json(d / "params.json", p)
        summ = {"name": name, "params": p, "n_confirms": j.n_confirms,
                "confirm_ns": c["confirm_ns"] if c else None,
                "confirm_rel_s": c["rel_s"] if c else None,
                "confirm_i": c["i"] if c else None,
                "elapsed_ms": c["elapsed_ms"] if c else None,
                "timer_start_ns": c["timer_start_ns"] if c else None,
                "timer_start_rel_s": (next(r["rel_s"] for r in logs if r["timer_start_ns"] == c["timer_start_ns"]) if c else None),
                "timer_start_v_mps": (next(r["v_mps"] for r in logs if r["timer_start_ns"] == c["timer_start_ns"]) if c else None)}
        write_json(d / "summary.json", summ)
        results[name] = summ
        print(name, summ)

    write_json(root / "comparison.json", {"before": results["before_vmax_0.10"], "after": results["after_vmax_0.05"]})
    print("retest written to", root)


if __name__ == "__main__":
    main()
