# -*- coding: utf-8 -*-
"""Step 2 (Task 2): measured thresholds + the continuous-stop judgement on the real stream.

Inputs : output/stream/odom.csv, map_odom.csv, images.csv, amcl_pose.csv
Outputs: output/task2/eval_table.csv      (each odom sample + composed map pose + err)
         output/task2/decision_log.csv    (per-record judgement: the "逐条日志")
         output/task2/threshold_stats.json
         output/task2/summary.json
         output/task2/confirm_handcalc.txt
"""
from __future__ import annotations

import bisect
import math
import statistics
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))

from w5lib import (OUTPUT, read_csv, read_json, load_params, load_target,
                   compose_map_base, ArrivalJudge, write_csv, write_json)

RUN_ID = "W5-RUN-01"
GOAL_ID = "W5-GOAL-0001"
MAP_ID = "p3_map"
POINT_NAME = "week5_stop_01"


def f(x):
    return None if x in ("", None) else float(x)


def main():
    odom = read_csv(OUTPUT / "stream" / "odom.csv")
    mo = read_csv(OUTPUT / "stream" / "map_odom.csv")
    summary = read_json(OUTPUT / "stream" / "stream_summary.json")
    images = read_csv(OUTPUT / "stream" / "images.csv")
    params = load_params()
    target = load_target()
    TX, TY = target["x"], target["y"]
    T0 = summary["bag"]["start_ns"]

    for r in odom:
        r["stamp_ns"] = int(r["stamp_ns"])
        for k in ("v_mps", "wz_radps", "x_odom", "y_odom"):
            r[k] = float(r[k])
    for m in mo:
        m["stamp_ns"] = int(m["stamp_ns"])
        for k in ("tx", "ty", "qz", "qw"):
            m[k] = float(m[k])

    mo_stamps = [m["stamp_ns"] for m in mo]

    # ---- per-sample localization: compose map->odom with odom pose ------
    eval_rows = []
    for i, o in enumerate(odom):
        st = o["stamp_ns"]
        k = bisect.bisect_right(mo_stamps, st) - 1
        if k >= 0:
            m = mo[k]
            xm, ym = compose_map_base((m["stamp_ns"], m["tx"], m["ty"], m["qz"], m["qw"]),
                                      (o["x_odom"], o["y_odom"]))
            age = st - m["stamp_ns"]
            err = math.hypot(xm - TX, ym - TY)
            pose_stamp = m["stamp_ns"]
        else:
            xm = ym = err = None
            age = None
            pose_stamp = None
        eval_rows.append({
            "i": i, "stamp_ns": st, "rel_s": round((st - T0) / 1e9, 6),
            "x_map": "" if xm is None else round(xm, 6),
            "y_map": "" if ym is None else round(ym, 6),
            "err_m": "" if err is None else round(err, 6),
            "pose_stamp_ns": "" if pose_stamp is None else pose_stamp,
            "pose_age_ms": "" if age is None else round(age / 1e6, 3),
            "v_mps": o["v_mps"], "wz_radps": o["wz_radps"],
        })
    write_csv(OUTPUT / "task2" / "eval_table.csv", eval_rows)

    # ---- threshold statistics --------------------------------------------
    v = [o["v_mps"] for o in odom]
    w = [o["wz_radps"] for o in odom]
    n_total = len(odom)

    # "static" = both channels exactly zero
    stat = [i for i in range(n_total) if v[i] == 0.0 and w[i] == 0.0]
    nz = [i for i in range(n_total) if v[i] == 0.0]
    print("n static exact:", len(stat), " n v==0:", len(nz))

    def runs(idx, stamps):
        """Return list of (start_i, end_i) maximal runs of consecutive indices."""
        out = []
        for i in idx:
            if out and i == out[-1][1] + 1:
                out[-1][1] = i
            else:
                out.append([i, i])
        return [{"start_i": a, "end_i": b,
                 "start_rel_s": round((stamps[a] - T0) / 1e9, 3),
                 "end_rel_s": round((stamps[b] - T0) / 1e9, 3),
                 "dur_s": round((stamps[b] - stamps[a]) / 1e9, 3)} for a, b in out]

    stamps = [o["stamp_ns"] for o in odom]

    # runs where v<=0.05 and wz<=0.05  (the stop qualification per-sample)
    qual_idx = [i for i in range(n_total) if v[i] <= params["v_stop_max_mps"] and w[i] <= params["wz_stop_max_radps"]]
    qual_runs = [r for r in runs(qual_idx, stamps) if r["dur_s"] >= 0.5]

    low_idx = [i for i in range(n_total) if 0.05 < v[i] <= 0.15]
    low_runs = [r for r in runs(low_idx, stamps) if r["dur_s"] >= 0.3]

    rot_idx = [i for i in range(n_total) if v[i] <= 0.05 and w[i] > 0.05]
    rot_runs = [r for r in runs(rot_idx, stamps) if r["dur_s"] >= 0.2]

    # map->odom age at odom stamps
    ages = []
    for i, o in enumerate(odom):
        st = o["stamp_ns"]
        k = bisect.bisect_right(mo_stamps, st) - 1
        if k >= 0:
            ages.append((st - mo_stamps[k]) / 1e6)

    dts = [(stamps[i + 1] - stamps[i]) / 1e6 for i in range(n_total - 1)]

    # first sample with err <= 0.35 (offline arrival event)
    first_ok = next(i for i in range(n_total) if eval_rows[i]["err_m"] not in ("", None)
                    and float(eval_rows[i]["err_m"]) <= params["dist_max_m"])

    stats = {
        "params": params,
        "n_total": n_total,
        "static_exact_zero": {"n": len(stat), "v_max": max(v[i] for i in stat), "wz_max": max(w[i] for i in stat),
                               "v_mean": 0.0, "v_std": 0.0},
        "v_zero_count": len(nz),
        "v_positive_lt_0.005": sum(1 for x in v if 0 < x < 0.005),
        "v_quantiles": {str(q): round(sorted(v)[int(q * (n_total - 1))], 4) for q in (0.5, 0.9, 0.99, 1.0)},
        "wz_quantiles": {str(q): round(sorted(w)[int(q * (n_total - 1))], 4) for q in (0.5, 0.9, 0.99, 1.0)},
        "odom_dt_ms": {"min": round(min(dts), 3), "median": round(statistics.median(dts), 3),
                        "max": round(max(dts), 3)},
        "map_odom_age_ms": {"n": len(ages), "median": round(statistics.median(ages), 3),
                             "p99": round(sorted(ages)[int(len(ages) * 0.99)], 3),
                             "max": round(max(ages), 3)},
        "map_odom_dt_ms": summary["map_odom"]["dt"],
        "qualifying_runs_ge_0.5s": qual_runs,
        "low_speed_runs_0.05_0.15_ge_0.3s": low_runs,
        "rotate_in_place_runs_ge_0.2s": rot_runs,
        "first_err_le_0.35_i": first_ok,
        "first_err_le_0.35_rel_s": eval_rows[first_ok]["rel_s"],
        "first_err_le_0.35_err_m": eval_rows[first_ok]["err_m"],
        "first_err_le_0.35_v": odom[first_ok]["v_mps"],
    }
    write_json(OUTPUT / "task2" / "threshold_stats.json", stats)

    # ---- run the judge over the complete real stream ---------------------
    j = ArrivalJudge(params)
    j.dispatch(T0, RUN_ID, GOAL_ID, MAP_ID, POINT_NAME, TX, TY)
    log = []
    success_idx = first_ok
    success_stamp = odom[success_idx]["stamp_ns"]

    for i, o in enumerate(odom):
        if i == success_idx:
            ok, res_reason = j.action_result(o["stamp_ns"], RUN_ID, GOAL_ID, 3)
            assert ok, res_reason
        er = eval_rows[i]
        err = None if er["err_m"] in ("", None) else float(er["err_m"])
        age = None if er["pose_age_ms"] in ("", None) else float(er["pose_age_ms"]) * 1e6
        rec = j.feed(o["stamp_ns"], o["v_mps"], o["wz_radps"], err, age)
        rec.update({
            "i": i, "rel_s": er["rel_s"], "run_id": RUN_ID, "goal_id": GOAL_ID,
            "map_id": MAP_ID, "point_name": POINT_NAME,
            "source": "real_odom+real_tf_map_odom",
            "x_map": er["x_map"], "y_map": er["y_map"],
        })
        log.append(rec)

    # confirm the expected result
    conf = [r for r in log if r["state"] == "CONFIRMED" and r["reason"] == "confirmed_once"]
    assert len(conf) == 1, [c["i"] for c in conf]
    c0 = conf[0]
    ci = c0["i"]
    prev = log[ci - 1]
    ts = c0["timer_start_ns"]

    fieldnames = ["i", "rel_s", "stamp_ns", "run_id", "goal_id", "map_id", "point_name",
                  "source", "v_mps", "wz_radps", "err_m", "pose_age_ms", "x_map", "y_map",
                  "timer_start_ns", "elapsed_ms", "state", "reason", "accepted",
                  "interrupted", "confirmed", "confirm_ns"]
    write_csv(OUTPUT / "task2" / "decision_log.csv", log, fieldnames)

    reason_counts = Counter(r["reason"] for r in log)
    out_summary = {
        "run_id": RUN_ID, "goal_id": GOAL_ID, "map_id": MAP_ID, "point_name": POINT_NAME,
        "target": {"x": TX, "y": TY, "yaw_deg": target["yaw_deg"]},
        "params": params,
        "dispatch_ns": T0,
        "success_event_ns": success_stamp,
        "success_event_rel_s": eval_rows[success_idx]["rel_s"],
        "success_event_source": "offline_field_record",
        "success_event_basis": "first real odom sample whose composed map-frame position is within 0.35 m of the target (err=%s m, v=%s m/s)"
                               % (eval_rows[success_idx]["err_m"], odom[success_idx]["v_mps"]),
        "n_samples": len(log),
        "n_confirms": j.n_confirms,
        "timer_start_i": ci if False else None,
        "timer_start_ns": ts,
        "timer_start_rel_s": eval_rows[[r["i"] for r in log if r["timer_start_ns"] == ts][0]]["rel_s"] if False else None,
        "confirm_ns": c0["confirm_ns"],
        "confirm_rel_s": c0["rel_s"],
        "confirm_elapsed_ms": c0["elapsed_ms"],
        "prev": {"i": prev["i"], "rel_s": prev["rel_s"], "stamp_ns": prev["stamp_ns"],
                  "elapsed_ms": prev["elapsed_ms"], "state": prev["state"], "reason": prev["reason"]},
        "counts_by_reason": dict(reason_counts),
    }
    # set timer start rel exactly
    startrow = next(r for r in log if r["timer_start_ns"] == ts)
    out_summary["timer_start_i"] = startrow["i"]
    out_summary["timer_start_rel_s"] = startrow["rel_s"]
    out_summary["first_confirm_index"] = ci
    write_json(OUTPUT / "task2" / "summary.json", out_summary)

    # first two image stamps strictly later than confirm_ns (for Week 6)
    after = [im for im in images if int(im["stamp_ns"]) > c0["confirm_ns"]]
    after_info = [{"stamp_ns": int(a["stamp_ns"]), "rel_s": a["rel_s"]} for a in after[:2]]
    out_summary["next_two_images_after_confirm"] = after_info
    out_summary["n_images_after_confirm"] = len(after)
    write_json(OUTPUT / "task2" / "summary.json", out_summary)

    # ---- hand calculation ------------------------------------------------
    lines = []
    lines.append("FIRST TIME THE 2 s HOLD IS SATISFIED (real stream, final params)")
    lines.append("=" * 70)
    lines.append("run_id=%s goal_id=%s map_id=%s point=%s" % (RUN_ID, GOAL_ID, MAP_ID, POINT_NAME))
    lines.append("offline success event stamp_ns = %d  (rel %.6f s, err %s m, v %s m/s)"
                 % (success_stamp, float(eval_rows[success_idx]["rel_s"]),
                    eval_rows[success_idx]["err_m"], odom[success_idx]["v_mps"]))
    lines.append("")
    lines.append("timer_start: i=%d  stamp_ns=%d  rel=%.6f s  (first qualifying sample)"
                 % (startrow["i"], ts, float(startrow["rel_s"])))
    lines.append("confirm    : i=%d  stamp_ns=%d  rel=%.6f s" % (ci, c0["stamp_ns"], float(c0["rel_s"])))
    lines.append("")
    lines.append("difference = %d - %d = %d ns = %.6f s  (>= 2.000000 s)"
                 % (c0["stamp_ns"], ts, c0["stamp_ns"] - ts, (c0["stamp_ns"] - ts) / 1e9))
    lines.append("")
    lines.append("PREVIOUS record i=%d  stamp_ns=%d  rel=%.6f s  elapsed=%.6f s  (< 2 s)"
                 % (prev["i"], prev["stamp_ns"], float(prev["rel_s"]), prev["elapsed_ms"] / 1000))
    lines.append("CURRENT  record i=%d  stamp_ns=%d  rel=%.6f s  elapsed=%.6f s  -> CONFIRMED"
                 % (ci, c0["stamp_ns"], float(c0["rel_s"]), c0["elapsed_ms"] / 1000))
    lines.append("")
    lines.append("v=%.6f m/s, |wz|=%.6f rad/s, err=%.6f m, pose_age=%.3f ms at the confirm record"
                 % (c0["v_mps"], c0["wz_radps"], c0["err_m"], c0["pose_age_ms"]))
    lines.append("next two image stamps strictly after confirm_ns: %s" % after_info)
    (OUTPUT / "task2" / "confirm_handcalc.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")

    print("\n".join(lines))
    print("\nreason counts:")
    for k, n in reason_counts.most_common():
        print("   %-32s %d" % (k, n))


if __name__ == "__main__":
    main()
