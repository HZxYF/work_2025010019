# -*- coding: utf-8 -*-
"""Step 7: small hand-off files (Week6 confirm record, short attempts table)."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))

from w5lib import OUTPUT, read_csv, read_json, write_csv, write_json

OUT = OUTPUT / "task3"


def main():
    s = read_json(OUTPUT / "task2" / "summary.json")
    log = read_csv(OUTPUT / "task2" / "decision_log.csv")

    record = {
        "run_id": s["run_id"],
        "goal_id": s["goal_id"],
        "map_id": s["map_id"],
        "point_name": s["point_name"],
        "confirm_ns": s["confirm_ns"],
        "confirm_rel_s": s["confirm_rel_s"],
        "event_source": "real_odom + real_tf_map_odom; success event = offline_field_record",
        "success_event_ns": s["success_event_ns"],
        "success_event_source": "offline_field_record",
        "timer_start_ns": s["timer_start_ns"],
        "elapsed_ms": s["confirm_elapsed_ms"],
        "rule": "Week6: in the same run and on the same clock, take two different raw images strictly later than confirm_ns",
        "next_two_image_stamps": s["next_two_images_after_confirm"],
        "n_images_strictly_after_confirm": s["n_images_after_confirm"],
    }
    write_json(OUT / "real_stream_confirm_record.json", record)

    # ---- short attempts interrupted before 2 s -------------------------
    attempts = []
    for i, r in enumerate(log):
        if r["reason"] == "accepted_start":
            # walk forward while accepted_continuing
            j = i
            while j + 1 < len(log) and log[j + 1]["reason"] == "accepted_continuing":
                j += 1
            nxt = log[j + 1] if j + 1 < len(log) else None
            attempts.append({
                "start_i": r["i"], "start_rel_s": float(r["rel_s"]), "start_stamp_ns": r["stamp_ns"],
                "last_accepted_rel_s": float(log[j]["rel_s"]),
                "elapsed_before_interrupt_ms": float(log[j]["elapsed_ms"]),
                "interrupted_by": nxt["reason"] if nxt else "end_of_log",
                "interrupt_rel_s": float(nxt["rel_s"]) if nxt else "",
                "confirmed": (nxt is not None and nxt["reason"] == "confirmed_once"),
            })
    write_csv(OUTPUT / "task2" / "short_attempts.csv", attempts)
    print("short attempts:", len(attempts))
    for a in attempts:
        print("  start %.3f  last accepted %.3f  elapsed %.1f ms -> %s" %
              (a["start_rel_s"], a["last_accepted_rel_s"], a["elapsed_before_interrupt_ms"], a["interrupted_by"]))
    print("confirm record ->", OUT / "real_stream_confirm_record.json")

    # amcl lag (excluding the stale first message)
    ap = read_csv(OUTPUT / "stream" / "amcl_pose.csv")
    lags = [(float(r["bag_rel_s"]) - float(r["rel_s"])) * 1000 for r in ap[1:]]
    print("amcl lag ms (excluding first): min %.1f max %.1f median %.1f" %
          (min(lags), max(lags), sorted(lags)[len(lags) // 2]))
    print("amcl first lag s:", (float(ap[0]["bag_rel_s"]) - float(ap[0]["rel_s"])))


if __name__ == "__main__":
    main()
