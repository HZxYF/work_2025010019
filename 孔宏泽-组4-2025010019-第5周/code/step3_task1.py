# -*- coding: utf-8 -*-
"""Step 3 (Task 1): three-point config, target association, boundary checks.

Outputs under output/task1/:
  week4_input_check.csv        - re-read Week4 original files and verify them
  three_points_validation.csv  - name uniqueness / coords / yaw / order of the copy
  event_fields.csv             - the event field table
  boundary_checks.csv          - 0.35 boundary, missing/stale/future pose, old run/goal ...
  synthetic_dispatch_log.csv   - A late result, B < 2 s, C normal stop (synthetic)
  task1_summary.json
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))

from w5lib import (CONFIG, OUTPUT, read_json, load_params, ArrivalJudge, write_csv, write_json)

T1 = OUTPUT / "task1"
T1.mkdir(parents=True, exist_ok=True)


def check_row(cid, item, detail, ok, note=""):
    return {"case_id": cid, "item": item, "detail": str(detail), "pass": bool(ok), "note": note}


# ---------------------------------------------------------------------------
# 1. re-read the Week4 originals (classroom target)
# ---------------------------------------------------------------------------
def week4_checks():
    cdir = CONFIG / "week4_original"
    site = yaml.safe_load((cdir / "site.yaml").read_text(encoding="utf-8"))
    wp = yaml.safe_load((cdir / "waypoints.yaml").read_text(encoding="utf-8"))
    gp = json.loads((cdir / "goal_preview.json").read_text(encoding="utf-8"))
    p = wp["points"][0]
    dev = site["device"]
    yaw_calc = math.degrees(math.atan2(dev["y"] - p["y"], dev["x"] - p["x"]))
    q = gp["orientation"]
    qnorm = math.sqrt(q["x"] ** 2 + q["y"] ** 2 + q["z"] ** 2 + q["w"] ** 2)
    yaw_read = math.degrees(2 * math.atan2(q["z"], q["w"]))

    b = site["bounds"]
    rows = [
        check_row("W4-01", "site.map_id", site["map_id"], site["map_id"] == "lab_a", "Week4 课堂地图"),
        check_row("W4-02", "bounds order", b, b["xmin"] < b["xmax"] and b["ymin"] < b["ymax"]),
        check_row("W4-03", "waypoints.frame", wp["frame"], wp["frame"] == "map"),
        check_row("W4-04", "single point kept", len(wp["points"]), len(wp["points"]) == 1),
        check_row("W4-05", "point in bounds", (p["x"], p["y"]),
                  b["xmin"] <= p["x"] <= b["xmax"] and b["ymin"] <= p["y"] <= b["ymax"]),
        check_row("W4-06", "yaw vs atan2(device-point)", "stored=%.2f calc=%.4f diff=%.4f" %
                  (p["yaw"], yaw_calc, abs(p["yaw"] - yaw_calc)), abs(p["yaw"] - yaw_calc) < 0.01),
        check_row("W4-07", "goal_preview.name", gp["name"], gp["name"] == p["name"]),
        check_row("W4-08", "goal_preview.frame_id", gp["frame_id"], gp["frame_id"] == wp["frame"]),
        check_row("W4-09", "goal_preview position", gp["position"],
                  gp["position"]["x"] == p["x"] and gp["position"]["y"] == p["y"] and gp["position"]["z"] == 0.0),
        check_row("W4-10", "quaternion unit norm", "%.12f" % qnorm, abs(qnorm - 1) < 1e-9),
        check_row("W4-11", "readback yaw = 2 atan2(z,w)", "%.4f deg" % yaw_read,
                  abs(yaw_read - p["yaw"]) < 0.01),
    ]
    write_csv(T1 / "week4_input_check.csv", rows)
    return {"site": site, "waypoints": wp, "goal_preview": gp, "checks": rows,
            "yaw_calc": yaw_calc, "yaw_read": yaw_read}


# ---------------------------------------------------------------------------
# 2. three-point copy validation
# ---------------------------------------------------------------------------
def three_point_validation(site):
    cdir = CONFIG / "lab_a_three_points"
    wp = yaml.safe_load((cdir / "waypoints.yaml").read_text(encoding="utf-8"))
    pts = wp["points"]
    b = site["bounds"]
    dev = site["device"]

    names = [p["name"] for p in pts]
    coords = [(p["x"], p["y"]) for p in pts]
    rows = []
    rows.append(check_row("P-01", "points count", len(pts), len(pts) == 3))
    rows.append(check_row("P-02", "names unique", names, len(set(names)) == len(names)))
    rows.append(check_row("P-03", "coordinates distinct", coords, len(set(coords)) == len(coords)))
    rows.append(check_row("P-04", "frame is map", wp["frame"], wp["frame"] == "map"))
    for i, p in enumerate(pts):
        inside = b["xmin"] <= p["x"] <= b["xmax"] and b["ymin"] <= p["y"] <= b["ymax"]
        yc = math.degrees(math.atan2(dev["y"] - p["y"], dev["x"] - p["x"]))
        rows.append(check_row("P-05-%d" % i, "%s in bounds" % p["name"], "(%s, %s)" % (p["x"], p["y"]), inside))
        rows.append(check_row("P-06-%d" % i, "%s yaw vs atan2" % p["name"],
                              "stored=%.2f calc=%.4f diff=%.4f" % (p["yaw"], yc, abs(p["yaw"] - yc)),
                              abs(p["yaw"] - yc) < 0.01))
        rows.append(check_row("P-07-%d" % i, "%s order: list index vs name suffix" % p["name"],
                              "index=%d" % i, p["name"] == "station_%d" % (i + 1)))
    rows.append(check_row("P-08", "dispatch order", names,
                          names == ["station_1", "station_2", "station_3"]))
    write_csv(T1 / "three_points_validation.csv", rows)
    return wp, rows


# ---------------------------------------------------------------------------
# 3. event field table
# ---------------------------------------------------------------------------
def event_fields():
    rows = [
        # group, field, type, unit, example, meaning
        ("target", "map_id", "str", "-", "p3_map", "地图标识；必须与定位/当前地图一致"),
        ("target", "target_name", "str", "-", "week5_stop_01", "点位/目标名（不是一次派发的 goal_id）"),
        ("target", "frame_id", "str", "-", "map", "参考系；误差只在 map 系里算"),
        ("target", "x_m / y_m", "float", "m", "-5.322054696 / 12.450762265", "现场目标坐标"),
        ("target", "yaw_deg", "float", "deg", "89.353505", "目标朝向（仅保存，不参与本次平面距离）"),
        ("dispatch", "run_id", "str", "-", "W5-RUN-01", "一次运行（一次派发会话）的编号"),
        ("dispatch", "goal_id", "str", "-", "W5-GOAL-0001", "每次派发的新目标号；同一点位重新派发也换新号"),
        ("dispatch", "dispatch_ns", "int64", "ns", "1797392856667076782", "派发时刻（本跑批用 bag 起点）"),
        ("result", "status", "int", "-", "3", "actionlib GoalStatus；仅 3=SUCCEEDED 可置成功标志"),
        ("result", "result_source", "str", "-", "offline_field_record", "成功事件的来源；手动录制包没有真实动作结果"),
        ("result", "result_ns", "int64", "ns", "1797392891506135282", "结果事件时刻（须 >= dispatch_ns）"),
        ("sample", "stamp_ns", "int64", "ns", "1797392896660603735", "odom 的 header.stamp，判定的唯一时钟"),
        ("sample", "v_mps", "float", "m/s", "0.0", "hypot(vx, vy)（本车 vy 恒 0）"),
        ("sample", "wz_radps", "float", "rad/s", "0.0", "abs(angular.z)"),
        ("sample", "err_m", "float", "m", "0.074841", "当前定位与目标的平面距离误差"),
        ("sample", "pose_age_ms", "float", "ms", "7.667", "stamp_ns - map->odom 的 header.stamp；<= 300 ms 有效"),
        ("judge", "timer_start_ns", "int64", "ns", "1797392896660603735", "本次连续计时的起点（清零后为 None）"),
        ("judge", "elapsed_ms", "float", "ms", "2005.806", "stamp_ns - timer_start_ns（连续计时累计时间）"),
        ("judge", "state", "enum", "-", "ACCUMULATING", "WAIT_SUCCESS / ARMED / ACCUMULATING / CONFIRMED"),
        ("judge", "reason", "str", "-", "accepted_continuing", "本条的判定原因（列表见 decision_log.csv）"),
        ("confirm", "confirm_ns", "int64", "ns", "1797392898666409915", "唯一确认时刻；之后所有消息只记 already_confirmed_ignored"),
    ]
    out = [{"group": g, "field": f, "type": t, "unit": u, "example": e, "meaning": m} for g, f, t, u, e, m in rows]
    write_csv(T1 / "event_fields.csv", out)
    return out


# ---------------------------------------------------------------------------
# 4. boundary / association checks (each in its own fresh judge)
# ---------------------------------------------------------------------------
class Seq:
    """Tiny builder to drive an ArrivalJudge with named timestamps (ms)."""

    def __init__(self, params, run="T-RUN", goal="T-GOAL"):
        self.j = ArrivalJudge(params)
        self.j.dispatch(0, run, goal, "p3_map", "week5_stop_01", 0.0, 0.0)
        self.run, self.goal = run, goal
        self.t = 0

    def arm(self, t=1):
        self.t = t
        return self.j.action_result(t, self.run, self.goal, 3)

    def feed(self, t_ms, v=0.0, w=0.0, err=0.1, age_ms=5.0):
        age_ns = None if age_ms is None else age_ms * 10**6
        return self.j.feed(t_ms * 10**6, v, w, err, age_ns)


def boundary_checks(params):
    rows = []

    def add(cid, cat, what, changed, expected, got, ok, reason):
        rows.append({"case_id": cid, "category": cat, "what": what, "changed_record": changed,
                     "expected": expected, "actual": got, "pass": ok, "reason": reason})

    # C01 exactly 0.35 -> allowed
    s = Seq(params); s.arm(1); r = s.feed(2000, err=0.35)
    add("C01", "位置边界", "误差恰为 0.35 m", "err_m = 0.35", "允许进入速度检查",
        r["reason"], r["accepted"] and r["reason"] == "accepted_start", "≤ 0.35 取等号")

    # C02 slightly over -> reject
    s = Seq(params); s.arm(1); r = s.feed(2000, err=0.350001)
    add("C02", "位置边界", "误差略超界 0.350001 m", "err_m = 0.350001", "拒绝，不能起算",
        r["reason"], (not r["accepted"]) and r["reason"] == "position_out_of_tolerance", "> 0.35 即拒绝")

    # C03 just inside
    s = Seq(params); s.arm(1); r = s.feed(2000, err=0.349999)
    add("C03", "位置边界", "误差略小于界 0.349999 m", "err_m = 0.349999", "允许进入速度检查",
        r["reason"], r["accepted"], "")

    # C04 missing localization
    s = Seq(params); s.arm(1); r = s.feed(2000, err=None, age_ms=None)
    add("C04", "定位异常", "缺定位", "err_m=None, pose_age_ms=None", "拒绝，不能起算",
        r["reason"], r["reason"] == "pose_missing", "无定位不能进入速度检查")

    # C05 stale
    s = Seq(params); s.arm(1); r = s.feed(2000, err=0.1, age_ms=301.0)
    add("C05", "定位异常", "过期定位 age=301 ms", "pose_age_ms=301 (>300)", "拒绝",
        r["reason"], r["reason"] == "pose_stale", "TTL=300 ms")

    # C06 future
    s = Seq(params); s.arm(1); r = s.feed(2000, err=0.1, age_ms=-1.0)
    add("C06", "定位异常", "未来定位 age=-1 ms", "pose_age_ms=-1", "拒绝",
        r["reason"], r["reason"] == "pose_from_future", "stamp 晚于当前不能使用")

    # C07 old run result
    s = Seq(params); ok, why = s.j.action_result(2, "T-RUN-OLD", "T-GOAL", 3)
    r = s.feed(2000)
    add("C07", "关联", "旧 run_id 的 status=3", "result run_id=T-RUN-OLD",
        "忽略，不置成功标志", why + "/" + r["reason"], (not ok) and why == "reject_result_old_run"
        and r["reason"] == "no_verified_success", "run_id 不匹配")

    # C08 other goal
    s = Seq(params); ok, why = s.j.action_result(2, "T-RUN", "T-GOAL-OLD", 3)
    r = s.feed(2000)
    add("C08", "关联", "别的 goal_id 的 status=3", "result goal_id=T-GOAL-OLD",
        "忽略，不置成功标志", why + "/" + r["reason"], (not ok) and why == "reject_result_other_goal"
        and r["reason"] == "no_verified_success", "goal_id 不匹配")

    # C09 not success
    s = Seq(params); ok, why = s.j.action_result(2, "T-RUN", "T-GOAL", 2)
    r = s.feed(2000)
    add("C09", "关联", "status != 3 (status=2)", "status=2", "不置成功标志，不能起算",
        why + "/" + r["reason"], (not ok) and r["reason"] == "no_verified_success", "仅 status==3")

    # C10 result before dispatch
    s = Seq(params); ok, why = s.j.action_result(0, "T-RUN", "T-GOAL", 3)  # stamp == dispatch is allowed
    s2 = Seq(params); ok2, why2 = s2.j.action_result(-1, "T-RUN", "T-GOAL", 3)
    add("C10", "关联", "result 时间早于 dispatch_ns", "result stamp=-1 < dispatch 0", "拒绝",
        why2, (not ok2) and why2 == "reject_result_before_dispatch", "")

    # C11 previous success / lock must be cleared by a new dispatch
    s = Seq(params); s.arm(1)
    for t in range(1000, 3001, 20):   # 20 ms step -> 2.0 s continuous, confirm at 3000 ms
        s.feed(t)
    pre_conf = s.j.n_confirms
    s.j.dispatch(5000, "T-RUN", "T-GOAL-2", "p3_map", "week5_stop_02", 0.0, 0.0)
    r = s.feed(6000)
    add("C11", "关联", "上一轮确认后重新派发新目标", "dispatch 新 goal_id=T-GOAL-2；旧确认不能继承",
        "success=False, timer 清空, 不确认", "success=%s timer=%s reason=%s" %
        (s.j.success, s.j.timer_start_ns, r["reason"]),
        pre_conf == 1 and not s.j.success and r["reason"] == "no_verified_success" and s.j.n_confirms == 0,
        "dispatch 清空 success/timer/lock")

    # C12 old goal's late success after re-dispatch must not arm the new goal
    s = Seq(params); s.arm(1)
    for t in range(1000, 3001, 20):
        s.feed(t)
    s.j.dispatch(5000, "T-RUN", "T-GOAL-2", "p3_map", "week5_stop_02", 0.0, 0.0)
    ok, why = s.j.action_result(6000, "T-RUN", "T-GOAL", 3)
    add("C12", "关联", "重新派发后旧目标的成功结果迟到", "result goal_id=T-GOAL (旧)", "忽略",
        why, (not ok) and why == "reject_result_other_goal", "")

    # C13 out-of-order timestamp
    s = Seq(params); s.arm(1); s.feed(2000)
    s.feed(3000); r = s.feed(2500)
    add("C13", "时间异常", "乱序时间戳 (2500 在 3000 之后)", "feed stamp 2500", "拒绝并清空计时",
        r["reason"] + ", timer=%s" % s.j.timer_start_ns,
        r["reason"] == "timestamp_out_of_order" and s.j.timer_start_ns is None, "必须重新起算")

    # C14 duplicate timestamp
    s = Seq(params); s.arm(1); s.feed(2000); r = s.feed(2000)
    add("C14", "时间异常", "重复时间戳", "同一条 2000 再来一次", "拒绝并清空计时",
        r["reason"] + ", timer=%s" % s.j.timer_start_ns,
        r["reason"] == "duplicate_timestamp" and s.j.timer_start_ns is None, "重复不能延长计时")

    # C15 gap too large
    s = Seq(params); s.arm(1); s.feed(2000); r = s.feed(2060)   # +60 ms > 50 ms
    add("C15", "时间异常", "采样间隔 60 ms > 50 ms", "feed stamp 2060", "不能延续旧计时，从本条重起",
        r["reason"] + ", elapsed_ms=%.1f" % r["elapsed_ms"],
        r["reason"] == "gap_restart" and r["elapsed_ms"] == 0.0, "重新积满 2 s")

    # C16 exact 2 s boundary
    s = Seq(params); s.arm(1); s.feed(2000)
    mid = None
    r = None
    for t in range(2050, 4001, 50):      # 50 ms step, all within max_gap
        r = s.feed(t)
        if t == 3900:
            mid = s.j.confirmed
    add("C16", "时长边界", "累计恰为 2000.000 ms", "timer_start=2000 ms, stamp=4000 ms",
        "3900 ms 时未确认，4000 ms 确认",
        "mid_confirmed=%s, at4000=%s" % (mid, r["reason"]),
        (not mid) and r["reason"] == "confirmed_once" and r["state"] == "CONFIRMED", "")

    # C17 after confirm keeps coming, never a second confirm
    s = Seq(params); s.arm(1)
    for t in range(1000, 3001, 20):
        s.feed(t)
    for t in range(3020, 3401, 20):
        s.feed(t)
    add("C17", "触发锁", "确认后继续来 20 条合格样本", "确认后 feed 20 条合格样本",
        "仍只有 1 次确认", "n_confirms=%d" % s.j.n_confirms,
        s.j.n_confirms == 1, "CONFIRMED 后 already_confirmed_ignored")

    write_csv(T1 / "boundary_checks.csv", rows)
    return rows


# ---------------------------------------------------------------------------
# 5. synthetic three-point dispatch test (A late result / B < 2 s / C normal)
# ---------------------------------------------------------------------------
def synthetic_dispatch(params):
    P = params
    j = ArrivalJudge(P)
    ev = []

    def dispatch(t, run, goal, name):
        j.dispatch(int(t * 1e9), run, goal, "lab_a", name, 0.0, 0.0)
        ev.append({"t_s": t, "event": "dispatch", "run_id": run, "goal_id": goal, "point_name": name,
                   "state": "ARMED?" , "elapsed_ms": "", "detail": "new dispatch -> success=False, timer=None, lock=False"})

    def result(t, run, goal, status):
        ok, why = j.action_result(int(t * 1e9), run, goal, status)
        ev.append({"t_s": t, "event": "action_result", "run_id": run, "goal_id": goal, "point_name": "",
                   "state": "success_armed" if ok else "unchanged", "elapsed_ms": "",
                   "detail": "status=%s -> %s" % (status, why)})

    def sample(t):
        rec = j.feed(int(t * 1e9), 0.0, 0.0, 0.12, 5 * 10**6)
        ev.append({"t_s": t, "event": "speed_sample", "run_id": j.run_id, "goal_id": j.goal_id,
                   "point_name": j.point_name, "state": rec["state"], "elapsed_ms": round(rec["elapsed_ms"], 3),
                   "detail": rec["reason"]})
        return rec

    RUN = "CLS-RUN-01"
    # synthetic samples are 20 ms apart (<= max_gap 50 ms)
    # A: dispatch, no result yet
    dispatch(0.00, RUN, "CLS-GOAL-0001", "station_1")
    for t in (0.02, 0.04):
        sample(t)
    # switch to B before A's result arrives
    dispatch(0.06, RUN, "CLS-GOAL-0002", "station_2")
    result(0.07, RUN, "CLS-GOAL-0001", 3)          # A's late result -> must be ignored
    sample(0.08)
    result(0.10, RUN, "CLS-GOAL-0002", 3)          # B's own success
    for k in range(51):                             # 0.12 .. 1.12 -> 0..1000 ms
        sample(round(0.12 + k * 0.02, 2))
    # switch to C before B reaches 2 s -> clears B's timer
    dispatch(1.12, RUN, "CLS-GOAL-0003", "station_3")
    result(1.14, RUN, "CLS-GOAL-0003", 3)
    for k in range(101):                            # 1.16 .. 3.16 -> 0..2000 ms -> confirm at 3.16
        sample(round(1.16 + k * 0.02, 2))
    for k in range(1, 8):                           # after confirm: 3.18..3.30
        sample(round(3.16 + k * 0.02, 2))

    write_csv(T1 / "synthetic_dispatch_log.csv", ev)

    conf = [(e["t_s"], e["point_name"]) for e in ev if e["detail"] == "confirmed_once"]
    summ = {"run_id": RUN,
            "goal_ids": ["CLS-GOAL-0001", "CLS-GOAL-0002", "CLS-GOAL-0003"],
            "points": ["station_1", "station_2", "station_3"],
            "n_confirms": j.n_confirms, "confirm_events": conf}
    write_json(T1 / "synthetic_dispatch_summary.json", summ)
    return ev, summ


def main():
    params = load_params()
    w4 = week4_checks()
    wp3, p3rows = three_point_validation(w4["site"])
    fields = event_fields()
    bc = boundary_checks(params)
    ev, syn = synthetic_dispatch(params)

    nfail = sum(1 for r in w4["checks"] if not r["pass"]) + sum(1 for r in p3rows if not r["pass"]) \
            + sum(1 for r in bc if not r["pass"])
    summ = {
        "week4_checks": {"n": len(w4["checks"]), "fail": sum(1 for r in w4["checks"] if not r["pass"])},
        "three_point_checks": {"n": len(p3rows), "fail": sum(1 for r in p3rows if not r["pass"]),
                                "points": [(p["name"], p["x"], p["y"], p["yaw"]) for p in wp3["points"]]},
        "boundary_checks": {"n": len(bc), "fail": sum(1 for r in bc if not r["pass"])},
        "synthetic": syn,
    }
    write_json(T1 / "task1_summary.json", summ)

    print("week4 checks:", len(w4["checks"]), "fail", summ["week4_checks"]["fail"])
    print("three-point checks:", len(p3rows), "fail", summ["three_point_checks"]["fail"])
    print("boundary checks:", len(bc), "fail", summ["boundary_checks"]["fail"])
    for r in bc:
        if not r["pass"]:
            print("  FAIL", r)
    print("synthetic confirms:", syn["confirm_events"])
    print("point yaws:", [(p["name"], p["yaw"]) for p in wp3["points"]])


if __name__ == "__main__":
    main()
