#!/usr/bin/env bash
# bench/run_bench.sh — the bench harness skeleton (jesus-loop "Land" seed).
#
# Contract:
#   run_bench.sh --phase {pre|post} [--wave N] [--session S] [--no-dry-run]
#
# WHAT THIS DOES TODAY (Land / Day-3 seed):
#   * parses + validates args (missing/invalid --phase -> exit 2)
#   * echoes the resolved 8-service + redpanda footprint PLAN (does NOT boot)
#   * reads the 5 lane ids from the criteria file
#   * emits ONE Schema B convergence row (verdict SKELETON, every lane PENDING)
#     to stdout AND appends it to the convergence ledger
#
# It proves the row SHAPE is viable and schema-valid. No session is driven and
# no measurement is taken yet — every lane_judgement is honestly "PENDING".
#
# Day-5/6 plug-in points are marked  # TODO[day5]  below.

set -euo pipefail

# ---------------------------------------------------------------------------
# Paths (repo-root anchored, independent of CWD)
# ---------------------------------------------------------------------------
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
EVIDENCE_DIR="$REPO_ROOT/.evidence-build/openreplay-ux-harness"
CRITERIA_FILE="$EVIDENCE_DIR/criteria.md"
LEDGER="$EVIDENCE_DIR/convergence.jsonl"
FORK_COMPOSE="$REPO_ROOT/openreplay-fork/scripts/docker-compose/docker-compose.yaml"
BENCH_COMPOSE="$REPO_ROOT/bench/compose.bench.yaml"

# The minimal real-detector footprint (Day-1 finding). Order is boot-friendly:
# datastores first, then ingest path, then redpanda (the sanctioned bootstrap).
FOOTPRINT_SERVICES=(postgresql clickhouse redis minio \
  http-openreplay sink-openreplay heuristics-openreplay chalice-openreplay \
  redpanda)

# ---------------------------------------------------------------------------
# Arg parsing
# ---------------------------------------------------------------------------
PHASE=""
WAVE=""
SESSION=""
DRY_RUN=1   # Land default: plan only, never boot.

usage() {
  echo "usage: run_bench.sh --phase {pre|post} [--wave N] [--session S] [--no-dry-run]" >&2
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --phase)      PHASE="${2:-}"; shift 2 ;;
    --phase=*)    PHASE="${1#*=}"; shift ;;
    --wave)       WAVE="${2:-}"; shift 2 ;;
    --wave=*)     WAVE="${1#*=}"; shift ;;
    --session)    SESSION="${2:-}"; shift 2 ;;
    --session=*)  SESSION="${1#*=}"; shift ;;
    --no-dry-run) DRY_RUN=0; shift ;;
    -h|--help)    usage; exit 0 ;;
    *) echo "run_bench.sh: unknown argument: $1" >&2; usage; exit 2 ;;
  esac
done

if [[ "$PHASE" != "pre" && "$PHASE" != "post" ]]; then
  echo "run_bench.sh: --phase must be exactly 'pre' or 'post' (got: '${PHASE:-<missing>}')" >&2
  usage
  exit 2
fi

WAVE="${WAVE:-0}"
SESSION="${SESSION:-unset}"

# ---------------------------------------------------------------------------
# Read the 5 lane ids from the criteria file (declared input, not hardcoded).
# Lanes are the `## lane-...` H2 headings in criteria.md.
# ---------------------------------------------------------------------------
if [[ ! -f "$CRITERIA_FILE" ]]; then
  echo "run_bench.sh: criteria file not found: $CRITERIA_FILE" >&2
  exit 1
fi

# macOS ships bash 3.2 (no `mapfile`); use a portable read loop.
LANES=()
while IFS= read -r _lane; do
  [[ -n "$_lane" ]] && LANES+=("$_lane")
done < <(grep -E '^## lane-' "$CRITERIA_FILE" | sed -E 's/^## (lane-[a-z0-9-]+).*/\1/')

if [[ "${#LANES[@]}" -eq 0 ]]; then
  echo "run_bench.sh: no lanes parsed from $CRITERIA_FILE" >&2
  exit 1
fi

# ---------------------------------------------------------------------------
# Echo the resolved footprint PLAN (no boot in Land).
# ---------------------------------------------------------------------------
echo "== bench plan =="
echo "phase            : $PHASE"
echo "wave             : $WAVE"
echo "session          : $SESSION"
echo "dry-run          : $DRY_RUN  (1 = plan only; Land default)"
echo "lanes (${#LANES[@]})        : ${LANES[*]}"
echo "footprint (${#FOOTPRINT_SERVICES[@]})    : ${FOOTPRINT_SERVICES[*]}"
echo "compose command  :"
echo "  docker compose \\"
echo "    -f $FORK_COMPOSE \\"
echo "    -f $BENCH_COMPOSE \\"
echo "    up -d ${FOOTPRINT_SERVICES[*]}"

if [[ "$DRY_RUN" -eq 0 ]]; then
  # TODO[day5]: real boot path. NOT implemented in the Land seed.
  #   1. docker compose -f "$FORK_COMPOSE" -f "$BENCH_COMPOSE" up -d "${FOOTPRINT_SERVICES[@]}"
  #   2. wait for redpanda healthcheck + clickhouse + chalice ready
  #   3. node bench/sessions/drive_session.mjs   # drive the scripted session
  #   4. wait for ingest (sink -> kafka -> heuristics -> clickhouse)
  #   5. for each lane: query ClickHouse via the issue-read contract:
  #        product_analytics.events
  #          INNER JOIN experimental.issues ON events.issue_id = issues.issue_id
  #        WHERE session_id = <S>
  #          AND events.project_id = <P> AND issues.project_id = <P>
  #          AND `$event_name` = 'ISSUE' AND issue_type = <enum>
  #      enum: click_rage=1 dead_click=2 bad_request=4 js_exception=19 mouse_thrashing=20
  #   6. compute real PASS/FAIL vs criteria.md thresholds (baseline_min / threshold.*)
  echo "run_bench.sh: --no-dry-run requested but real boot is a Day-5 TODO; refusing to fake a boot." >&2
  exit 3
fi

# ---------------------------------------------------------------------------
# Emit ONE Schema B convergence row. Python3 guarantees valid JSON.
# Verdict SKELETON; every lane_judgement is the honest PENDING sentinel.
# TODO[day5]: replace the PENDING sentinel + verdict with real measured
#             PASS/FAIL strings from the ClickHouse issue-read query above.
# ---------------------------------------------------------------------------
ROW="$(
  PHASE="$PHASE" WAVE="$WAVE" SESSION="$SESSION" \
  LANES_CSV="$(IFS=,; echo "${LANES[*]}")" \
  python3 - <<'PY'
import json, os, time

phase   = os.environ["PHASE"]
wave    = os.environ["WAVE"]
session = os.environ["SESSION"]
lanes   = [l for l in os.environ["LANES_CSV"].split(",") if l]

pending = "PENDING - bench skeleton, no session driven yet"

row = {
    "ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    "wave_id": wave,
    "evidence_run_id": f"land-skeleton-{phase}-w{wave}",
    "sources": ["criteria.md", "bench/run_bench.sh", "bench/compose.bench.yaml"],
    "reddit_used": False,
    "criteria_count": len(lanes),
    "lanes_passing_pre": 0,
    "lanes_passing_post": 0,
    "jesus_loop_session": session,
    "verdict": "SKELETON",
    "lane_judgement": {lane: pending for lane in lanes},
    "recommendation": "Land seed only: row shape is schema-valid; no session "
                      "driven and no ClickHouse measurement taken. Day-5 plugs "
                      "in the real boot + Playwright session + issue-read query.",
}
print(json.dumps(row, separators=(",", ":")))
PY
)"

echo "$ROW"
printf '%s\n' "$ROW" >> "$LEDGER"
echo "run_bench.sh: appended 1 Schema B row to $LEDGER" >&2
