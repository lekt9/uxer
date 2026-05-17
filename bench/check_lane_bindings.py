#!/usr/bin/env python3
# bench/check_lane_bindings.py
#
# SIGNAL 1 (jesus-loop "Luminaries"): falsifiable lane-binding consistency.
#
# Asserts the 1:1 contract between the cited criteria, the LANES.md contract,
# the demo-app trigger sources, the App.tsx router, and the real ClickHouse
# issue enum. Prints PASS per assertion. Exits 0 only if every assertion
# holds; nonzero printing the first drift otherwise. stdlib only.

import os
import re
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CRITERIA = os.path.join(REPO, ".evidence-build/openreplay-ux-harness/criteria.md")
LANES_MD = os.path.join(REPO, "demo-app/src/triggers/LANES.md")
APP_TSX = os.path.join(REPO, "demo-app/src/App.tsx")
TRIG_DIR = os.path.join(REPO, "demo-app/src/triggers")

EXPECTED_LANES = {
    "lane-01-dead-click",
    "lane-02-click-rage",
    "lane-03-bad-request",
    "lane-04-js-exception",
    "lane-05-mouse-thrash",
}
# Real ClickHouse issue enum names (run_bench.sh:121 / issues_ch).
CH_ENUM = {"dead_click", "click_rage", "bad_request", "js_exception", "mouse_thrashing"}
# Each lane id maps to exactly one trigger source file.
LANE_TRIGGER = {
    "lane-01-dead-click": "DeadClickTrigger.tsx",
    "lane-02-click-rage": "ClickRageTrigger.tsx",
    "lane-03-bad-request": "BadRequestTrigger.tsx",
    "lane-04-js-exception": "JsExceptionTrigger.tsx",
    "lane-05-mouse-thrash": "MouseThrashTrigger.tsx",
}


def read(path):
    with open(path, "r", encoding="utf-8") as fh:
        return fh.read()


def fail(msg):
    print("FAIL: " + msg)
    sys.exit(1)


def main():
    crit = read(CRITERIA)
    lanes_md = read(LANES_MD)
    app = read(APP_TSX)

    crit_lanes = set(re.findall(r"^## (lane-[a-z0-9-]+)", crit, re.M))
    if crit_lanes != EXPECTED_LANES:
        fail("criteria.md lane ids %s != expected %s" % (sorted(crit_lanes), sorted(EXPECTED_LANES)))
    print("PASS: criteria.md declares the 5 expected lane ids")

    # LANES.md rows: | lane id | route | selector | issue_type |
    rows = re.findall(
        r"^\|\s*(lane-[a-z0-9-]+)\s*\|\s*`([^`]+)`\s*\|\s*`(\[data-testid=\"[^\"]+\"\])`\s*\|\s*`([a-z_]+)`",
        lanes_md, re.M)
    md_lanes = {r[0] for r in rows}
    if md_lanes != EXPECTED_LANES:
        fail("LANES.md lane ids %s != expected %s" % (sorted(md_lanes), sorted(EXPECTED_LANES)))
    print("PASS: LANES.md table declares the 5 expected lane ids")

    if crit_lanes != md_lanes:
        fail("criteria.md lanes %s != LANES.md lanes %s" % (sorted(crit_lanes), sorted(md_lanes)))
    print("PASS: criteria.md lane set == LANES.md lane set")

    by_lane = {r[0]: {"route": r[1], "selector": r[2], "issue_type": r[3]} for r in rows}

    for lane in sorted(EXPECTED_LANES):
        row = by_lane[lane]

        if row["issue_type"] not in CH_ENUM:
            fail("lane %s issue_type '%s' not a real ClickHouse enum name %s"
                 % (lane, row["issue_type"], sorted(CH_ENUM)))

        trig_path = os.path.join(TRIG_DIR, LANE_TRIGGER[lane])
        trig_src = read(trig_path)
        testids = set(re.findall(r'data-testid="([^"]+)"', trig_src))
        want_id = re.search(r'data-testid="([^"]+)"', row["selector"]).group(1)
        if want_id not in testids:
            fail("lane %s selector data-testid=\"%s\" not found in %s (found %s)"
                 % (lane, want_id, LANE_TRIGGER[lane], sorted(testids)))

        route = row["route"].lstrip("#")
        if ("'%s'" % route) not in app:
            fail("lane %s route '%s' not referenced in App.tsx" % (lane, route))

        print("PASS: %s bound: route %s -> %s [%s] -> issue_type %s"
              % (lane, row["route"], LANE_TRIGGER[lane], want_id, row["issue_type"]))

    print("PASS: all 5 lanes bind criteria + LANES.md + trigger source + router + CH enum")
    sys.exit(0)


if __name__ == "__main__":
    main()
