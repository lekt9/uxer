# Criteria: openreplay-ux-harness

Cited acceptance lanes. Every lane is anchored to a frustration class
OpenReplay declares in the forked source, not to an opinion about good UX. The
bench (`bench/run_bench.sh`) is the only thing that may move a lane. Thresholds
below are declared inputs the bench reads; they are not encoded in the harness
or any persona.

Corpus: the OpenReplay-declared frustration taxonomy on disk at
`/Users/lekt9/Projects/openreplay-ux-harness/openreplay-fork/`. Canonical enum
`frontend/app/types/session/issue.ts:3-13`. Issues query surface
`api/chalicelib/core/issues/issues_ch.py`.

Lane state model: a lane is RED pre-PR (OpenReplay counts the frustration in
the scripted synthetic session) and must be GREEN post-PR (count below
threshold) with no other lane regressed. A lane that has no pre-PR RED reading
is INVALID, not GREEN: an unmeasured frustration is not a fixed one.

---

## lane-01-dead-click

- issue_type: `dead_click`
- citation: `openreplay-fork/backend/pkg/handlers/web/deadClick.go` (the real
  detector that defines what a dead click is in the telemetry);
  `openreplay-fork/frontend/app/types/session/issue.ts:11`
- demo-app trigger: an element styled to look interactive (cursor, hover, button
  affordance) with no click handler bound.
- pre-PR expectation: OpenReplay records `dead_click` issues on the trigger
  selector in the scripted session (lane RED, count >= baseline_min).
- post-PR threshold: `dead_click` count on that selector drops below
  `threshold.dead_click` for an equivalent scripted session.
- pass text contract: lane judgement string begins `PASS` only when the post
  count is below threshold and the pre count was at or above baseline_min.

## lane-02-click-rage

- issue_type: `click_rage`
- citation: `openreplay-fork/backend/pkg/handlers/web/clickRage.go` (the real
  rage detector); `openreplay-fork/frontend/app/types/session/issue.ts:8`
- demo-app trigger: a submit control that produces no visible state change for
  several seconds after the first click, inviting repeated clicks.
- pre-PR expectation: OpenReplay records `click_rage` on the control (lane RED).
- post-PR threshold: `click_rage` count drops below `threshold.click_rage`
  (the fix gives immediate feedback or disables the control on first click).

## lane-03-bad-request

- issue_type: `bad_request`
- citation: `openreplay-fork/frontend/app/types/session/issue.ts:6`
- demo-app trigger: a form POST that returns a non-2xx response with nothing
  surfaced to the user.
- pre-PR expectation: OpenReplay records `bad_request` for the form endpoint
  in the session (lane RED).
- post-PR threshold: `bad_request` count for that endpoint drops below
  `threshold.bad_request` (the fix handles the failure path and surfaces it).

## lane-04-js-exception

- issue_type: `js_exception`
- citation: `openreplay-fork/frontend/app/types/session/issue.ts:5`
- demo-app trigger: a render path that throws when an expected field is
  missing.
- pre-PR expectation: OpenReplay records `js_exception` on that route (RED).
- post-PR threshold: `js_exception` count on that route drops below
  `threshold.js_exception` (the fix guards the missing field).

## lane-05-mouse-thrash

- issue_type: `mouse_thrashing`
- citation: `openreplay-fork/frontend/app/types/session/issue.ts:9`
- demo-app trigger: a list whose items reflow under the cursor during scroll,
  forcing erratic mouse correction.
- pre-PR expectation: OpenReplay records `mouse_thrashing` on that view (RED).
- post-PR threshold: `mouse_thrashing` count drops below
  `threshold.mouse_thrashing` (the fix stabilises layout during scroll).

---

## Thresholds (declared input, read by the bench)

```yaml
baseline_min: 1          # a lane must have at least this many pre-PR issues to be a valid RED
threshold:
  dead_click: 1          # post-PR count strictly below this is GREEN
  click_rage: 1
  bad_request: 1
  js_exception: 1
  mouse_thrashing: 1
```

These numbers are conservative bootstrap values for a single scripted session
(one synthetic user, one pass per trigger). They are revised in the
construction wave once the pre-PR baseline run reports real counts. They are
read by the bench, never compiled into the harness.

## Completion

Every lane GREEN, falsifier VERDICT PROMOTE, no lane failed or regressed,
judged over the real read-model fields. Never a verdict-string compare.
