#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""任务 2：校验场地配置(site.yaml)和点位配置(waypoints.yaml)

用法（在 Week4 根目录下）:
    python scripts/validate_config.py
    python scripts/validate_config.py --waypoints errors/missing_field_waypoints.yaml

检查分两部分：
  格式  —— 文件能否解析、必填字段是否齐全、类型对不对、数值是否有限
  位置  —— 边界顺序对不对，点是否落在闭区间 [xmin,xmax]×[ymin,ymax] 内

任何一项 FAIL，进程退出码为 1；全部 PASS 才是 0。
"""

import argparse
import math
import sys
from collections import OrderedDict
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SITE = ROOT / "lab_a" / "site.yaml"
DEFAULT_WAYPOINTS = ROOT / "lab_a" / "waypoints.yaml"

REQUIRED_SITE = ("map_id", "bounds", "device")
REQUIRED_BOUNDS = ("xmin", "xmax", "ymin", "ymax")
REQUIRED_POINT = ("name", "x", "y", "yaw")


def is_num(v):
    """是数值、不是布尔，并且是有限的（排除 NaN / ±Inf）。"""
    return (isinstance(v, (int, float)) and not isinstance(v, bool)
            and math.isfinite(v))


class Report(object):
    def __init__(self):
        self.items = []          # [check_id, ok, text]

    def add(self, cid, ok, text):
        self.items.append((cid, bool(ok), text))
        return ok

    @property
    def ok(self):
        return all(ok for _, ok, _ in self.items)

    def render(self, title=""):
        lines = []
        if title:
            lines.append("")
            lines.append("=" * 70)
            lines.append(title)
            lines.append("=" * 70)
        for cid, ok, text in self.items:
            lines.append("[%s] %-4s %s" % ("PASS" if ok else "FAIL", cid, text))
        n_fail = sum(1 for _, ok, _ in self.items if not ok)
        lines.append("-" * 70)
        lines.append("小计: %d 项，通过 %d，失败 %d -> %s"
                     % (len(self.items), len(self.items) - n_fail, n_fail,
                        "合格" if n_fail == 0 else "不合格"))
        return "\n".join(lines)


def load_yaml(path):
    """返回 (data, err_text)。"""
    try:
        with open(path, "r", encoding="utf-8") as f:
            return yaml.safe_load(f), None
    except FileNotFoundError:
        return None, "文件不存在: %s" % path
    except yaml.YAMLError as e:
        return None, "YAML 解析失败: %s" % e
    except Exception as e:                                  # noqa: BLE001
        return None, "读取失败: %s" % e


def check_site(site_path, rep):
    """校验 site.yaml，返回 (site_dict_or_None, bounds_dict_or_None)。"""
    site_path = Path(site_path)

    data, err = load_yaml(site_path)
    if not rep.add("S01", data is not None and isinstance(data, dict),
                   "site.yaml 可解析且顶层是映射%s" % ("" if not err else "  -> " + err)):
        return None, None

    missing = [k for k in REQUIRED_SITE if k not in data]
    rep.add("S02", not missing, "必填字段 map_id / bounds / device 齐全%s"
            % ("" if not missing else "  -> 缺少: %s" % missing))

    mid = data.get("map_id")
    rep.add("S03", isinstance(mid, str) and mid.strip() != "",
            "map_id 是非空字符串  ->  %r" % (mid,))

    # 目录名应当与地图标识一致
    parent_name = site_path.resolve().parent.name
    rep.add("S04", isinstance(mid, str) and parent_name == mid,
            "site.yaml 所在目录名 == map_id  ->  %r vs %r" % (parent_name, mid))

    bounds = data.get("bounds")
    ok_struct = isinstance(bounds, dict) and all(k in bounds for k in REQUIRED_BOUNDS)
    rep.add("S05", ok_struct, "bounds 是映射且含 xmin/xmax/ymin/ymax")
    if not ok_struct:
        bounds = None
    else:
        bad = [k for k in REQUIRED_BOUNDS if not is_num(bounds.get(k))]
        rep.add("S06", not bad, "bounds 四个值都是有限数值%s"
                % ("" if not bad else "  -> 这些值不是有限数: %s (%r)"
                   % (bad, {k: bounds.get(k) for k in bad})))

        if not bad:
            ok_order = bounds["xmin"] < bounds["xmax"] and bounds["ymin"] < bounds["ymax"]
            rep.add("S07", ok_order,
                    "边界顺序正确: xmin(%.3f) < xmax(%.3f), ymin(%.3f) < ymax(%.3f)"
                    % (bounds["xmin"], bounds["xmax"], bounds["ymin"], bounds["ymax"]))
            if not ok_order:
                bounds = None
        else:
            bounds = None

    dev = data.get("device")
    ok_dev = isinstance(dev, dict) and "x" in dev and "y" in dev
    rep.add("S08", ok_dev, "device 是映射且含 x/y")
    if ok_dev:
        bad_d = [k for k in ("x", "y") if not is_num(dev.get(k))]
        rep.add("S09", not bad_d, "device 的 x/y 是有限数值%s"
                % ("" if not bad_d else "  -> 不是有限数: %s" % bad_d))
    return data, bounds


def check_waypoints(wp_path, bounds, rep, label="waypoints.yaml"):
    """校验 waypoints.yaml。bounds 来自 site.yaml，不在本文件里写死。"""
    wp_path = Path(wp_path)

    data, err = load_yaml(wp_path)
    if not rep.add("W01", data is not None and isinstance(data, dict),
                   "%s 可解析且顶层是映射%s" % (label, "" if not err else "  -> " + err)):
        return None

    # frame 必须是 map；坐标都在 map 平面下解释
    frame = data.get("frame")
    rep.add("W02", frame == "map", "参考系 frame == 'map'  ->  %r" % (frame,))

    pts = data.get("points")
    ok_list = isinstance(pts, list)
    rep.add("W03", ok_list, "points 是列表")
    if not ok_list:
        return None
    rep.add("W04", len(pts) == 1, "points 只含一个点（单点列表）  ->  实际 %d 个" % len(pts))
    if len(pts) == 0:
        return None

    pt = pts[0]
    if not rep.add("W05", isinstance(pt, dict), "点位是映射"):
        return None

    missing = [k for k in REQUIRED_POINT if k not in pt]
    rep.add("W06", not missing, "点位必填字段 name/x/y/yaw 齐全%s"
            % ("" if not missing else "  -> 缺少: %s" % missing))

    name = pt.get("name")
    rep.add("W07", isinstance(name, str) and name.strip() != "",
            "name 是非空字符串  ->  %r" % (name,))

    bad_num = [k for k in ("x", "y", "yaw") if not is_num(pt.get(k))]
    rep.add("W08", not bad_num, "x、y、yaw 都是有限数值%s"
            % ("" if not bad_num else "  -> 不是有限数: %s (%r)"
               % (bad_num, {k: pt.get(k) for k in bad_num})))

    # x、y 都必须是有限数值才谈得上判断位置
    if not bad_num and all(k in pt for k in ("x", "y")):
        x, y = float(pt["x"]), float(pt["y"])
        if bounds is None:
            rep.add("W09", False, "site.yaml 的 bounds 不可用，无法检查停车边界")
            rep.add("W10", False, "site.yaml 的 bounds 不可用，无法检查停车边界")
        else:
            okx = bounds["xmin"] <= x <= bounds["xmax"]
            oky = bounds["ymin"] <= y <= bounds["ymax"]
            rep.add("W09", okx,
                    "x=%.3f 在闭区间 [%.3f, %.3f] 内%s"
                    % (x, bounds["xmin"], bounds["xmax"],
                       "" if okx else "  -> 越界 %+.3f m"
                       % (x - bounds["xmax"] if x > bounds["xmax"]
                          else x - bounds["xmin"])))
            rep.add("W10", oky,
                    "y=%.3f 在闭区间 [%.3f, %.3f] 内%s"
                    % (y, bounds["ymin"], bounds["ymax"],
                       "" if oky else "  -> 越界 %+.3f m"
                       % (y - bounds["ymax"] if y > bounds["ymax"]
                          else y - bounds["ymin"])))
            rep.add("W11", okx and oky,
                    "点位 (%.3f, %.3f) 在停车区闭区间内" % (x, y))
    return data


def validate(site_path=DEFAULT_SITE, wp_path=DEFAULT_WAYPOINTS, title=""):
    rep = Report()
    site, bounds = check_site(site_path, rep)
    check_waypoints(wp_path, bounds, rep, label=Path(wp_path).name)
    return rep


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--site", default=str(DEFAULT_SITE))
    ap.add_argument("--waypoints", default=str(DEFAULT_WAYPOINTS))
    args = ap.parse_args()

    rep = validate(args.site, args.waypoints)
    print("site      : %s" % args.site)
    print("waypoints : %s" % args.waypoints)
    print(rep.render())
    sys.exit(0 if rep.ok else 1)


if __name__ == "__main__":
    main()
