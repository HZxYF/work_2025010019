# -*- coding: utf-8 -*-
"""Step 4 (Task 3): synthetic test copies of the real stream + expected/actual table.

Every scenario is built from the SAME real measured records (from the offline
success event onwards); only the stated record(s) are changed or added.
Outputs under output/task3/<scenario>/ and output/task3/expected_vs_actual.csv.
"""
from __future__ import annotations

import copy
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))

from w5lib import (OUTPUT, read_csv, read_json, load_params, load_target,
                   ArrivalJudge, write_csv, write_json)

OUT = OUTPUT / "task3"
RUN_ID = "W5-RUN-01"
GOAL_ID = "W5-GOAL-0001"
MAP_ID = "p3_map"
POINT_NAME = "week5_stop_01"


def load_base():
    eval_rows = read_csv(OUTPUT / "task2" / "eval_table.csv")
    stats = read_json(OUTPUT / "task2" / "threshold_stats.json")
    s = int(stats["first_err_le_0.35_i"])
    base = []
    for r in eval_rows[s:]:
        base.append({
            "i": int(r["i"]), "stamp_ns": int(r["stamp_ns"]), "rel_s": float(r["rel_s"]),
            "v": float(r["v_mps"]), "wz": float(r["wz_radps"]),
            "err": float(r["err_m"]), "age_ms": float(r["pose_age_ms"]),
        })
    return base, s


class Sim:
    def __init__(self, params=load_params()):
        self.p = params
        self.t0 = read_json(OUTPUT / "stream" / "stream_summary.json")["bag"]["start_ns"]
        tgt = load_target()
        self.tx, self.ty = tgt["x"], tgt["y"]

    def fresh(self):
        j = ArrivalJudge(self.p)
        j.dispatch(self.t0, RUN_ID, GOAL_ID, MAP_ID, POINT_NAME, self.tx, self.ty)
        return j

    def run(self, rows, j=None, success_stamp=None):
        """Feed rows (already a slice of the real stream) with one success event."""
        if j is None:
            j = self.fresh()
        logs = []
        armed = False
        for r in rows:
            if not armed:
                st = success_stamp if success_stamp is not None else rows[0]["stamp_ns"]
                if r["stamp_ns"] >= st:
                    ok, why = j.action_result(st, RUN_ID, GOAL_ID, 3)
                    armed = True
            rec = j.feed(r["stamp_ns"], r["v"], r["wz"], r["err"], r["age_ms"] * 1e6)
            rec["i"] = r["i"]; rec["rel_s"] = r["rel_s"]; rec["stamp_ns"] = r["stamp_ns"]
            logs.append(rec)
        return j, logs


def confirm_rows(logs):
    return [r for r in logs if r.get("reason") == "confirmed_once"]


def find_i(logs, i, key="reason"):
    for r in logs:
        if r["i"] == i:
            return r[key]
    return None


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    params = load_params()
    base, s0 = load_base()
    sim = Sim(params)

    # ---- baseline -------------------------------------------------------
    j, base_log = sim.run(base)
    bconf = confirm_rows(base_log)
    assert len(bconf) == 1
    b = bconf[0]
    base_confirm_ns = b["confirm_ns"]

    table = []

    def record(name, label, changed, expected, logs, j, checks, extra=None):
        conf = confirm_rows(logs)
        n = len(conf)
        actual = ("confirm i=%d rel=%.6f s elapsed=%.3f ms; n_confirms=%d"
                  % (conf[0]["i"], conf[0]["rel_s"], conf[0]["elapsed_ms"], n)) if conf else "no confirmation (n_confirms=0)"
        ok = bool(checks)
        table.append({"scenario": name, "label": label, "changed_record": changed,
                      "expected": expected, "actual": actual, "pass": ok})
        summ = {"scenario": name, "label": label, "changed_record": changed, "expected": expected,
                "actual": actual, "pass": ok, "n_confirms": n,
                "confirm_ns": (conf[0]["confirm_ns"] if conf else None),
                "confirm_i": (conf[0]["i"] if conf else None),
                "confirm_rel_s": (conf[0]["rel_s"] if conf else None),
                "elapsed_ms": (conf[0]["elapsed_ms"] if conf else None),
                "timer_start_ns": (conf[0]["timer_start_ns"] if conf else None)}
        if extra:
            summ.update(extra)
        d = OUT / name
        d.mkdir(parents=True, exist_ok=True)
        write_json(d / "summary.json", summ)
        write_csv(d / "decision_log.csv", logs)
        return summ

    # T01 normal arrival
    record("T01_normal", "正常到达（真流，无改动）", "无改动；success 事件 = 34.839059 s 的实测记录",
           "恰 1 次确认：i=4000, rel=41.999333 s, elapsed=2.005806 s",
           base_log, j,
           len(bconf) == 1 and b["i"] == 4000 and abs(b["confirm_ns"] - 1797392898666409915) == 0,
           extra={"n_after_confirm_ignored": sum(1 for r in base_log if r["reason"] == "already_confirmed_ignored")})

    # T02 position out of tolerance: change err of i=3950 to 0.36
    rows = copy.deepcopy(base)
    hit = next(r for r in rows if r["i"] == 3950)
    old_err = hit["err"]; hit["err"] = 0.36
    j2, log2 = sim.run(rows)
    c2 = confirm_rows(log2)[0] if confirm_rows(log2) else None
    rec2 = find_i(log2, 3950)
    record("T02_position_out", "位置超差（把 i=3950 的 err 改为 0.36 m）",
           "i=3950, rel=41.474380 s: err_m %.6f -> 0.360000（仅此一条）" % old_err,
           "i=3950 被 position_out_of_tolerance 打断，清空计时；下一条重新起算，再满 2 s 才确认",
           log2, j2,
           rec2 == "position_out_of_tolerance" and c2 is not None and c2["confirm_ns"] != base_confirm_ns,
           extra={"rejected_i": 3950, "rejected_reason": rec2,
                  "restart_i": c2["i"] if c2 else None,
                  "restart_timer_start_ns": c2["timer_start_ns"] if c2 else None})

    # T03 speed interruption: change v of i=3950 to 0.20
    rows = copy.deepcopy(base)
    hit = next(r for r in rows if r["i"] == 3950)
    hit["v"] = 0.20
    j3, log3 = sim.run(rows)
    c3 = confirm_rows(log3)[0] if confirm_rows(log3) else None
    rec3 = find_i(log3, 3950)
    record("T03_speed_interrupt", "速度中断（把 i=3950 的 v 改为 0.20 m/s）",
           "i=3950, rel=41.474380 s: v_mps 0.000000 -> 0.200000（仅此一条）",
           "i=3950 被 linear_speed_over_limit 打断，清空计时；下一条重新起算，再满 2 s 才确认",
           log3, j3,
           rec3 == "linear_speed_over_limit" and c3 is not None and c3["confirm_ns"] != base_confirm_ns,
           extra={"rejected_i": 3950, "rejected_reason": rec3,
                  "restart_i": c3["i"] if c3 else None})

    # T04 sampling gap: delete i=3950..3960
    rows = [r for r in copy.deepcopy(base) if not (3950 <= r["i"] <= 3960)]
    j4, log4 = sim.run(rows)
    c4 = confirm_rows(log4)[0] if confirm_rows(log4) else None
    gap_rec = next((r for r in log4 if r["reason"] == "gap_restart" and r["i"] >= 3961), None)
    record("T04_sample_gap", "采样断档（删除 i=3950..3960 共 11 条）",
           "删除 i=3950..3960 共 11 条记录；原 3949 -> 3961 间隔 %.1f ms" %
           ((next(r for r in base if r["i"] == 3961)["stamp_ns"] - next(r for r in base if r["i"] == 3949)["stamp_ns"]) / 1e6),
           "i=3961 与上一条合格记录间隔 > 50 ms -> gap_restart，从 3961 重新计满 2 s",
           log4, j4,
           gap_rec is not None and gap_rec["i"] == 3961 and c4 is not None and c4["confirm_ns"] != base_confirm_ns,
           extra={"gap_restart_i": gap_rec["i"] if gap_rec else None,
                  "gap_ms": (next(r for r in base if r["i"] == 3961)["stamp_ns"] - next(r for r in base if r["i"] == 3949)["stamp_ns"]) / 1e6})

    # T05 only two low-speed records far apart: keep i=3809 and i=4000
    rows = [copy.deepcopy(r) for r in base if r["i"] in (3809, 4000)]
    j5, log5 = sim.run(rows)
    record("T05_two_far_records", "只有两条相隔很久的低速记录（i=3809 与 i=4000）",
           "只保留 i=3809 和 i=4000 两条合格记录（其余全部删除）",
           "不确认：两条间隔 %.3f s > 50 ms，第二条 gap_restart（elapsed=0）" % 2.005806,
           log5, j5,
           len(confirm_rows(log5)) == 0 and log5[-1]["reason"] == "gap_restart",
           extra={"second_reason": log5[-1]["reason"], "second_elapsed_ms": log5[-1]["elapsed_ms"]})

    # T06 duplicate timestamp: duplicate i=3950 after itself
    rows = copy.deepcopy(base)
    pos = next(k for k, r in enumerate(rows) if r["i"] == 3950)
    rows.insert(pos + 1, copy.deepcopy(rows[pos]))
    j6, log6 = sim.run(rows)
    c6 = confirm_rows(log6)[0] if confirm_rows(log6) else None
    dups = [r for r in log6 if r["reason"] == "duplicate_timestamp"]
    record("T06_duplicate_stamp", "重复时间戳（i=3950 的记录重复一次）",
           "在 i=3950 之后插入同 stamp_ns 的副本一条（stamp=%d）" % next(r for r in base if r["i"] == 3950)["stamp_ns"],
           "duplicate_timestamp -> 清空计时；下一条重新起算，再满 2 s 才确认",
           log6, j6,
           len(dups) == 1 and c6 is not None and c6["confirm_ns"] != base_confirm_ns,
           extra={"duplicate_reason": dups[0]["reason"] if dups else None})

    # T07 out-of-order timestamp: after 3950 insert a copy of earlier i=3930
    rows = copy.deepcopy(base)
    pos = next(k for k, r in enumerate(rows) if r["i"] == 3950)
    old = copy.deepcopy(next(r for r in base if r["i"] == 3930))
    rows.insert(pos + 1, old)
    j7, log7 = sim.run(rows)
    c7 = confirm_rows(log7)[0] if confirm_rows(log7) else None
    ooo = [r for r in log7 if r["reason"] == "timestamp_out_of_order"]
    record("T07_out_of_order", "倒序时间戳（在 i=3950 后插入 i=3930 的旧时间记录）",
           "在 i=3950 之后插入 i=3930 的副本（stamp=%d，早于当前 %d）" %
           (old["stamp_ns"], next(r for r in base if r["i"] == 3950)["stamp_ns"]),
           "timestamp_out_of_order -> 清空计时；下一条重新起算，再满 2 s 才确认",
           log7, j7,
           len(ooo) == 1 and c7 is not None and c7["confirm_ns"] != base_confirm_ns,
           extra={"out_of_order_reason": ooo[0]["reason"] if ooo else None})

    # T08 old goal success after a new dispatch (after baseline confirm)
    rows = [r for r in base if r["i"] > 4000]
    j8 = sim.fresh()
    # dispatch the new goal at the first post-confirm stamp
    dit = rows[0]["stamp_ns"]
    j8.dispatch(dit, RUN_ID, "W5-GOAL-0002", MAP_ID, POINT_NAME, sim.tx, sim.ty)
    ok8, why8 = j8.action_result(dit, RUN_ID, GOAL_ID, 3)      # old goal id
    log8 = []
    for r in rows:
        rec = j8.feed(r["stamp_ns"], r["v"], r["wz"], r["err"], r["age_ms"] * 1e6)
        rec["i"] = r["i"]; rec["rel_s"] = r["rel_s"]; rec["stamp_ns"] = r["stamp_ns"]
        log8.append(rec)
    record("T08_old_goal_success", "旧 goal 的成功结果迟到（新 goal 已派发）",
           "i=4001 时刻派发新 goal W5-GOAL-0002；随后送入旧 goal W5-GOAL-0001 的 status=3",
           "旧结果被 reject_result_other_goal 忽略；新 goal 的 success 仍为 False；0 次确认",
           log8, j8,
           (not ok8) and why8 == "reject_result_other_goal" and j8.n_confirms == 0,
           extra={"result_acceptance": why8, "success_flag": j8.success, "n_confirms": j8.n_confirms})
    # write a small log for the T08 header events too
    write_json(OUT / "T08_old_goal_success" / "header_event.json",
               {"dispatch_ns": dit, "new_goal_id": "W5-GOAL-0002",
                "old_goal_result_status": 3, "old_goal_result_reason": why8})

    # T09 messages keep arriving after confirmation (baseline)
    record("T09_after_confirm_messages", "确认后继续来消息（真流确认后的 3666 条）",
           "无改动；看 i>4000 的 3666 条合格样本是否会产生第二次确认",
           "仍只有 1 次确认；之后全部 already_confirmed_ignored",
           base_log, j,
           len(bconf) == 1 and sum(1 for r in base_log if r["reason"] == "already_confirmed_ignored") == 3666,
           extra={"n_after_confirm_ignored": 3666})

    # T10 sustained creep (synthetic copy): v=0.06 for i=3809..4100
    rows = copy.deepcopy(base)
    for r in rows:
        if 3809 <= r["i"] <= 4100:
            r["v"] = 0.06
    j10, log10 = sim.run(rows)
    c10 = confirm_rows(log10)[0] if confirm_rows(log10) else None
    creep_rng = [r for r in log10 if 3809 <= r["i"] <= 4100]
    creep_confirmed = [r for r in creep_rng if r["reason"] == "confirmed_once"]
    first_after = next((r for r in log10 if r["i"] > 4100), None)
    record("T10_creep_vs_stop", "持续低速缓行 vs 真正停稳（合成副本：i=3809..4100 的 v 改为 0.06 m/s）",
           "i=3809..4100 共 %d 条：v_mps 改为 0.06（其余字段不变）" % len(creep_rng),
           "缓行期间不得确认（线性速度超限）；缓行结束后从第一条恢复 v=0 的样本重新起算，再满 2 s 才确认",
           log10, j10,
           len(creep_confirmed) == 0 and c10 is not None and c10["i"] > 4100,
           extra={"creep_n": len(creep_rng),
                  "creep_first_rel_s": creep_rng[0]["rel_s"] if creep_rng else None,
                  "creep_last_rel_s": creep_rng[-1]["rel_s"] if creep_rng else None,
                  "first_after_creep_i": first_after["i"] if first_after else None,
                  "first_after_creep_reason": first_after["reason"] if first_after else None,
                  "creep_reasons": sorted(set(r["reason"] for r in creep_rng))})

    write_csv(OUT / "expected_vs_actual.csv", table)
    write_json(OUT / "task3_summary.json", {"n_scenarios": len(table),
                                             "n_pass": sum(1 for t in table if t["pass"]),
                                             "baseline_confirm_ns": base_confirm_ns,
                                             "scenarios": table})

    for t in table:
        print("%-24s %s  %s" % (t["scenario"], "PASS" if t["pass"] else "FAIL", t["actual"]))
    print("\nbaseline: confirm i=%d rel=%s ns=%s" % (b["i"], b["rel_s"], b["confirm_ns"]))


if __name__ == "__main__":
    main()
