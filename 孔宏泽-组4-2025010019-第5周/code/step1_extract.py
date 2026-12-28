# -*- coding: utf-8 -*-
"""Step 1: read week5_stop.bag and write plain CSV streams.

Input  (not stored in git): week5_stop.bag  (REP-103 bag, ROS1)
Output: output/stream/odom.csv, map_odom.csv, amcl_pose.csv, images.csv,
        output/stream/stream_summary.json
"""
from __future__ import annotations

import math
import os
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))

from w5lib import OUTPUT, write_csv, write_json  # noqa: E402

from rosbags.rosbag1 import Reader  # noqa: E402
from rosbags.typesys import Stores, get_typestore, get_types_from_msg  # noqa: E402

DEFAULT_BAG = Path(r"C:\Users\18747\Documents\week5-task\week5_stop.bag")


def pct(a, p):
    a = sorted(a)
    return a[min(len(a) - 1, int(len(a) * p))]


def dt_stats(stamps):
    d = [(stamps[i + 1] - stamps[i]) / 1e6 for i in range(len(stamps) - 1)]
    d = [x for x in d if x > 0]
    return {
        "min_ms": round(min(d), 3), "median_ms": round(statistics.median(d), 3),
        "p99_ms": round(pct(d, 0.99), 3), "max_ms": round(max(d), 3),
    }


def main():
    bag = Path(sys.argv[1] if len(sys.argv) > 1 else os.environ.get("WEEK5_BAG", str(DEFAULT_BAG)))
    out = OUTPUT / "stream"
    out.mkdir(parents=True, exist_ok=True)

    r = Reader(bag)
    r.open()
    T0, T1 = r.start_time, r.end_time
    ts = get_typestore(Stores.ROS1_NOETIC)
    for c in r.connections:
        if c.msgtype == "tf2_msgs/msg/TFMessage":
            ts.register(get_types_from_msg(c.msgdef.data, c.msgtype))
            break

    inventory = []
    for c in r.connections:
        inventory.append({
            "topic": c.topic, "msgtype": c.msgtype, "count": c.msgcount,
            "callerid": (c.ext.callerid if c.ext else ""),
        })
    inventory.sort(key=lambda x: x["topic"])
    msg_count = r.message_count

    odom, odom_tf, map_odom, amcl_pose, images = [], [], [], [], []
    tf_pairs = {}
    stat_errors = 0

    for conn, bag_ns, raw in r.messages():
        topic = conn.topic
        if topic == "/odom":
            m = ts.deserialize_ros1(raw, conn.msgtype)
            st = m.header.stamp.sec * 10**9 + m.header.stamp.nanosec
            tw = m.twist.twist
            quat = m.pose.pose.orientation
            odom.append({
                "stamp_ns": st,
                "rel_s": round((st - T0) / 1e9, 6),
                "bag_rel_s": round((bag_ns - T0) / 1e9, 6),
                "x_odom": m.pose.pose.position.x,
                "y_odom": m.pose.pose.position.y,
                "yaw_deg": round(math.degrees(math.atan2(2 * (quat.w * quat.z + quat.x * quat.y),
                                                          1 - 2 * (quat.y ** 2 + quat.z ** 2))), 4),
                "vx": tw.linear.x, "vy": tw.linear.y, "wz": tw.angular.z,
                "v_mps": round(math.hypot(tw.linear.x, tw.linear.y), 6),
                "wz_radps": round(abs(tw.angular.z), 6),
                "frame_id": m.header.frame_id, "child_frame_id": m.child_frame_id,
            })
        elif topic == "/tf":
            caller = conn.ext.callerid if conn.ext else ""
            m = ts.deserialize_ros1(raw, conn.msgtype)
            for tr in m.transforms:
                pair = (tr.header.frame_id, tr.child_frame_id)
                tf_pairs[pair] = tf_pairs.get(pair, 0) + 1
                st = tr.header.stamp.sec * 10**9 + tr.header.stamp.nanosec
                t = tr.transform.translation
                q = tr.transform.rotation
                if pair == ("map", "odom"):
                    map_odom.append({
                        "stamp_ns": st, "rel_s": round((st - T0) / 1e9, 6),
                        "tx": t.x, "ty": t.y,
                        "qz": q.z, "qw": q.w,
                        "yaw_deg": round(math.degrees(2 * math.atan2(q.z, q.w)), 4),
                    })
                elif pair == ("odom", "base_link"):
                    odom_tf.append({"stamp_ns": st, "tx": t.x, "ty": t.y, "qz": q.z, "qw": q.w})
        elif topic == "/amcl_pose":
            m = ts.deserialize_ros1(raw, conn.msgtype)
            st = m.header.stamp.sec * 10**9 + m.header.stamp.nanosec
            pp = m.pose.pose
            quat = pp.orientation
            amcl_pose.append({
                "stamp_ns": st, "rel_s": round((st - T0) / 1e9, 6),
                "bag_rel_s": round((bag_ns - T0) / 1e9, 6),
                "x": pp.position.x, "y": pp.position.y,
                "yaw_deg": round(math.degrees(math.atan2(2 * (quat.w * quat.z + quat.x * quat.y),
                                                          1 - 2 * (quat.y ** 2 + quat.z ** 2))), 4),
                "cov_xx": m.pose.covariance[0], "cov_yy": m.pose.covariance[7],
                "frame_id": m.header.frame_id,
            })
        elif topic.startswith("/ascamera_hp60c_ln_1/rgb/image0"):
            m = ts.deserialize_ros1(raw, conn.msgtype)
            st = m.header.stamp.sec * 10**9 + m.header.stamp.nanosec
            images.append({
                "stamp_ns": st, "rel_s": round((st - T0) / 1e9, 6),
                "bag_rel_s": round((bag_ns - T0) / 1e9, 6),
                "frame_id": m.header.frame_id, "width": int(m.width), "height": int(m.height),
                "encoding": m.encoding, "step": int(m.step),
            })

    r.close()
    for a in (odom, odom_tf, map_odom, amcl_pose, images):
        a.sort(key=lambda x: x["stamp_ns"])

    write_csv(out / "odom.csv", odom)
    write_csv(out / "map_odom.csv", map_odom)
    write_csv(out / "amcl_pose.csv", amcl_pose)
    write_csv(out / "images.csv", images)
    write_csv(out / "odom_tf_check.csv", odom_tf)

    # ---- consistency: odom.pose vs /tf odom->base_link -----------------
    tf_by_stamp = {x["stamp_ns"]: x for x in odom_tf}
    dmax = 0.0
    nmatch = 0
    for o in odom:
        t = tf_by_stamp.get(o["stamp_ns"])
        if t is not None:
            nmatch += 1
            dmax = max(dmax, abs(o["x_odom"] - t["tx"]), abs(o["y_odom"] - t["ty"]))
    if dmax > 1e-9:
        stat_errors += 1

    # ---- time ranges -------------------------------------------------------
    def rng(rows):
        return {"count": len(rows), "first_stamp_ns": rows[0]["stamp_ns"],
                "last_stamp_ns": rows[-1]["stamp_ns"],
                "first_rel_s": round((rows[0]["stamp_ns"] - T0) / 1e9, 6),
                "last_rel_s": round((rows[-1]["stamp_ns"] - T0) / 1e9, 6),
                "dt": dt_stats([x["stamp_ns"] for x in rows])}

    od = rng(odom); mo = rng(map_odom); im = rng(images); ap = rng(amcl_pose)

    common_start = max(od["first_stamp_ns"], mo["first_stamp_ns"], im["first_stamp_ns"])
    common_end = min(od["last_stamp_ns"], mo["last_stamp_ns"], im["last_stamp_ns"])

    summary = {
        "bag": {"file": bag.name, "size_bytes": bag.stat().st_size,
                 "start_ns": T0, "end_ns": T1,
                 "duration_s": round((T1 - T0) / 1e9, 6), "message_count": msg_count},
        "topics": inventory,
        "tf_pairs": {"%s -> %s" % k: v for k, v in sorted(tf_pairs.items())},
        "odom": {**od, "frame_id": "odom", "child_frame_id": "base_link",
                  "unit": "linear m/s, angular rad/s",
                  "max_v_mps": max(x["v_mps"] for x in odom),
                  "max_wz_radps": max(x["wz_radps"] for x in odom),
                  "monotonic": all(odom[i]["stamp_ns"] < odom[i + 1]["stamp_ns"] for i in range(len(odom) - 1))},
        "map_odom": {**mo, "frame_id": "map", "child_frame_id": "odom"},
        "amcl_pose": {**ap, "frame_id": "map",
                       "note": "first stamp is %.3f s earlier than the bag start (stale pose)" %
                               ((T0 - amcl_pose[0]["stamp_ns"]) / 1e9),
                       "lag_ms_rel_bag": [round(x["bag_rel_s"] * 1000 - x["rel_s"] * 1000, 1) for x in amcl_pose]},
        "images": {**im, "frame_id": images[0]["frame_id"], "width": images[0]["width"],
                    "height": images[0]["height"], "encoding": images[0]["encoding"],
                    "step": images[0]["step"]},
        "common_interval_odom_mapodom_image": {
            "start_ns": common_start, "end_ns": common_end,
            "start_rel_s": round((common_start - T0) / 1e9, 6),
            "end_rel_s": round((common_end - T0) / 1e9, 6),
            "duration_s": round((common_end - common_start) / 1e9, 6),
        },
        "odom_vs_tf_odom_base": {"matched_stamps": nmatch, "max_abs_diff_m": dmax},
    }
    write_json(out / "stream_summary.json", summary)

    print("extracted streams ->", out)
    for k in ("odom", "map_odom", "images", "amcl_pose"):
        v = summary[k]
        print(f"  {k:10s} n={v['count']:5d}  rel {v['first_rel_s']:8.3f} -> {v['last_rel_s']:8.3f}  dt(med)={v['dt']['median_ms']} ms")
    print("  common interval:", summary["common_interval_odom_mapodom_image"])
    print("  odom vs tf check:", summary["odom_vs_tf_odom_base"])
    print("  amcl note:", summary["amcl_pose"]["note"])
    print("  tf pairs:", summary["tf_pairs"])


if __name__ == "__main__":
    main()
