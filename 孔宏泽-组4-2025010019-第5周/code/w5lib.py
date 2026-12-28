# -*- coding: utf-8 -*-
"""Week 5 shared helpers: paths, IO, the arrival/stop state machine.

The state machine is intentionally independent of ROS: it consumes plain
numbers (stamp_ns, v, wz, err_m, pose_age_ns) and returns one decision record
per speed sample.  All timestamps are int nanoseconds on the bag clock.
"""
from __future__ import annotations

import csv
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "config"
OUTPUT = ROOT / "output"
IMAGES = ROOT / "images"


# ---------------------------------------------------------------------------
# small IO helpers
# ---------------------------------------------------------------------------
def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def write_json(path, obj):
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def write_csv(path, rows, fieldnames=None):
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    rows = list(rows)
    if fieldnames is None:
        fieldnames = list(rows[0].keys()) if rows else []
    with p.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for r in rows:
            w.writerow(r)
    return p


def read_csv(path):
    with Path(path).open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def load_params(name="params_final.json"):
    """Return the numeric parameter dict (drop the _comment key)."""
    raw = read_json(CONFIG / name)
    return {k: v for k, v in raw.items() if not k.startswith("_")}


def load_target():
    """Field target of week5_stop_01 on p3_map (only for the offline check)."""
    import yaml

    d = yaml.safe_load((CONFIG / "p3_map" / "week5_stop_01.yaml").read_text(encoding="utf-8"))
    return d


# ---------------------------------------------------------------------------
# planar transform helpers (map -> odom is planar: z = 0, roll = pitch = 0)
# ---------------------------------------------------------------------------
def planar_yaw(qz, qw):
    """yaw of a pure-z quaternion."""
    return 2.0 * math.atan2(qz, qw)


def compose_map_base(map_odom, odom_pose):
    """Compose map->odom with the odom-frame base pose.

    map_odom: (stamp_ns, tx, ty, qz, qw)
    odom_pose: (x, y) in odom frame
    returns x_map, y_map
    """
    _, tx, ty, qz, qw = map_odom
    x, y = odom_pose
    yaw = planar_yaw(qz, qw)
    c, s = math.cos(yaw), math.sin(yaw)
    return tx + c * x - s * y, ty + s * x + c * y


# ---------------------------------------------------------------------------
# ArrivalJudge: one run / one goal / one point at a time
# ---------------------------------------------------------------------------
class ArrivalJudge:
    """判断到达与连续停稳.

    States that appear in the log:
      WAIT_SUCCESS : no verified action result (status == 3) for this run+goal
      ARMED        : success is verified, but the last sample did not qualify
      ACCUMULATING : samples qualify and the 2 s timer is running
      CONFIRMED    : one confirmation issued; trigger lock is closed
    """

    def __init__(self, params):
        self.p = dict(params)
        self.run_id = None
        self.goal_id = None
        self.map_id = None
        self.point_name = None
        self.target = None
        self.dispatch_ns = None

        self.success = False
        self.confirmed = False
        self.confirm_ns = None
        self.n_confirms = 0
        self.timer_start_ns = None
        self.last_qual_ns = None
        self.last_stamp_ns = None

    # -- dispatch ----------------------------------------------------------
    def dispatch(self, stamp_ns, run_id, goal_id, map_id, point_name, tx, ty):
        """Start a new run/goal.  Clears success flag, timer and trigger lock."""
        self.run_id = run_id
        self.goal_id = goal_id
        self.map_id = map_id
        self.point_name = point_name
        self.target = (tx, ty)
        self.dispatch_ns = int(stamp_ns)

        self.success = False
        self.confirmed = False
        self.confirm_ns = None
        self.n_confirms = 0
        self.timer_start_ns = None
        self.last_qual_ns = None
        self.last_stamp_ns = None
        return {
            "event": "dispatch", "stamp_ns": int(stamp_ns),
            "run_id": run_id, "goal_id": goal_id, "map_id": map_id,
            "point_name": point_name, "x_m": tx, "y_m": ty,
            "cleared": ["success_flag", "timer_start", "trigger_lock"],
        }

    # -- action result -----------------------------------------------------
    def action_result(self, stamp_ns, run_id, goal_id, status):
        """Feed an action-result style event.  Returns (accepted, reason)."""
        if run_id != self.run_id:
            return False, "reject_result_old_run"
        if goal_id != self.goal_id:
            return False, "reject_result_other_goal"
        if int(stamp_ns) < self.dispatch_ns:
            return False, "reject_result_before_dispatch"
        if status != 3:
            return False, "reject_result_not_success_status_%s" % status
        if self.confirmed:
            return False, "reject_result_already_confirmed"
        self.success = True
        return True, "success_armed"

    # -- one speed sample --------------------------------------------------
    def feed(self, ts_ns, v_mps, wz_radps, err_m, pose_age_ns):
        """Judge one valid speed sample.

        err_m        : planar distance to the target, or None if no localization
        pose_age_ns  : ts_ns - localization stamp (negative = from the future)
        """
        ts_ns = int(ts_ns)
        rec = {
            "stamp_ns": ts_ns,
            "v_mps": float(v_mps),
            "wz_radps": float(wz_radps),
            "err_m": None if err_m is None else float(err_m),
            "pose_age_ms": None if pose_age_ns is None else float(pose_age_ns) / 1e6,
            "timer_start_ns": self.timer_start_ns,
            "elapsed_ms": 0.0,
            "state": "",
            "reason": "",
            "accepted": False,
            "interrupted": False,
            "confirmed": self.confirmed,
            "confirm_ns": self.confirm_ns,
        }

        # already locked: later messages can never produce another confirmation
        if self.confirmed:
            rec["state"] = "CONFIRMED"
            rec["reason"] = "already_confirmed_ignored"
            rec["confirm_ns"] = self.confirm_ns
            return rec

        if not self.success:
            rec["state"] = "WAIT_SUCCESS"
            rec["reason"] = "no_verified_success"
            return rec

        # non-increasing message time: duplicate or out-of-order -> break the timer
        if self.last_stamp_ns is not None and ts_ns <= self.last_stamp_ns:
            was = self.timer_start_ns is not None
            self.timer_start_ns = None
            self.last_qual_ns = None
            rec["state"] = "ARMED"
            rec["reason"] = ("duplicate_timestamp" if ts_ns == self.last_stamp_ns
                             else "timestamp_out_of_order")
            rec["interrupted"] = was
            rec["timer_start_ns"] = None
            return rec

        self.last_stamp_ns = ts_ns

        # quality gates, in this order: localization -> position -> speeds
        if err_m is None or pose_age_ns is None:
            reason = "pose_missing"
        elif pose_age_ns < 0:
            reason = "pose_from_future"
        elif pose_age_ns > self.p["pose_ttl_s"] * 1e9:
            reason = "pose_stale"
        elif err_m > self.p["dist_max_m"]:
            reason = "position_out_of_tolerance"
        elif v_mps > self.p["v_stop_max_mps"]:
            reason = "linear_speed_over_limit"
        elif wz_radps > self.p["wz_stop_max_radps"]:
            reason = "angular_speed_over_limit"
        else:
            reason = None

        if reason is not None:
            was = self.timer_start_ns is not None
            self.timer_start_ns = None
            self.last_qual_ns = None
            rec["state"] = "ARMED"
            rec["reason"] = reason
            rec["interrupted"] = was
            rec["timer_start_ns"] = None
            return rec

        # all gates passed: does the timer continue or restart?
        gap_limit = self.p["max_gap_s"] * 1e9
        if self.last_qual_ns is not None and (ts_ns - self.last_qual_ns) <= gap_limit:
            # continue the accumulation
            rec["reason"] = "accepted_continuing"
        else:
            if self.last_qual_ns is not None:
                rec["reason"] = "gap_restart"
            else:
                rec["reason"] = "accepted_start"
            self.timer_start_ns = ts_ns

        self.last_qual_ns = ts_ns
        elapsed_ns = ts_ns - self.timer_start_ns
        rec["accepted"] = True
        rec["state"] = "ACCUMULATING"
        rec["timer_start_ns"] = self.timer_start_ns
        rec["elapsed_ms"] = elapsed_ns / 1e6

        if elapsed_ns >= self.p["hold_s"] * 1e9:
            self.confirmed = True
            self.confirm_ns = ts_ns
            self.n_confirms += 1
            rec["state"] = "CONFIRMED"
            rec["reason"] = "confirmed_once"
            rec["confirmed"] = True
            rec["confirm_ns"] = ts_ns
        return rec
