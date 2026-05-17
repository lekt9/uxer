# SPEC: openreplay-ux-harness

A closed loop that turns real user frustration into merged PRs. OpenReplay
(forked) is the sensor. A frustration extractor turns its declared telemetry
into a cited evidence corpus. `/autonomous-build-harness` routes that corpus
into a build engine that writes one PR into the vibecoded app. The same
OpenReplay signals re-measured after the PR are the score.

Produced by the `/autonomous-build-harness` L1 INTAKE wave on 2026-05-17. This
is the spec only. No construction wave has run. Construction is a later
invocation, gated by the bench declared here.

---

## 1. Problem (verbatim)

> solve how vibecoded breaks easily with bad ux. fork openreplay/openreplay,
> use its telemetry to understand how users use the product, agentically write
> PRs via /autonomous-build-harness into vibecoded software based on user
> frustrations.

Vibecoded software ships fast and breaks on contact with real users: buttons
that look clickable but do nothing, forms that fail silently, screens that
throw on an edge case. The author never sees it because they never rage-click
their own app. The signal exists, it just never reaches the person who can fix
it. This harness closes that gap with no human in the loop.

## 2. Architecture (closed loop, five stages)

```
  demo vibecoded app  --instrumented by-->  OpenReplay fork (SENSOR)
        ^                                          |
        | PR merged                                | declared issues
        |                                          v
  /falsifier-gated-build  <-- PR --  EXTRACTOR (issues -> cited evidence cards)
        ^ (VERIFY)                                  |
        |                                           v
   /autonomous-build-harness  <-- cited criteria -- CRITERIA (.evidence-build)
        (CONSTRUCT, routes to self-build)
```

1. SENSOR. The OpenReplay fork at `openreplay-fork/` instruments the demo app
   with the OpenReplay tracker. It captures sessions and the frustration issue
   types OpenReplay itself declares. We fork rather than use the SaaS so the
   extractor can read the issue store directly and so a structured
   frustration-export surface can be added inside the fork if the existing
   query surface is insufficient.

2. EXTRACTOR. `extractor/` reads OpenReplay's declared issues for a session
   window, clusters them by `(issue_type, target_selector, route)`, ranks by
   `occurrences * distinct_sessions`, and emits one evidence card per cluster.
   Each card cites the real OpenReplay issue rows and a session replay URL.
   Substrate-enables guard: the extractor surfaces only issue types OpenReplay
   declares (Section 4). It never invents a frustration category absent from
   the telemetry.

3. CRITERIA. Each cluster becomes one acceptance lane in
   `.evidence-build/openreplay-ux-harness/criteria.md`. A lane cites the
   OpenReplay issue rows behind it. The lane passes when the targeted
   frustration signal drops below its declared threshold after the PR and no
   other lane regresses. Criteria come only from cited telemetry, never from an
   opinion about what good UX is.

4. CONSTRUCT. `/autonomous-build-harness` reads the criteria and routes the
   highest-ranked cluster to a build engine (route hint: `self-build`, because
   the demo app is an existing codebase with a declarative bench). The engine
   writes exactly one PR into the demo app per wave.

5. VERIFY. `/falsifier-gated-build` runs the six honest-green gates on the PR.
   Then the bench (Section 6) drives the scripted synthetic session again and
   re-reads the OpenReplay-declared issue counts. The targeted lane must go
   from RED to GREEN with no regressed lane. The bench row is the score. The
   loop re-fires on the next-ranked cluster.

## 3. Targets and repos

| Role | Path | Notes |
|------|------|-------|
| Primary target (PRs land here) | `demo-app/` | The vibecoded app. Deliberately UX-fragile. Created in the construction wave. |
| Sensor | `openreplay-fork/` | Forked from `openreplay/openreplay` to `github.com/lekt9/openreplay`, cloned 2026-05-17. |
| Extractor | `extractor/` | Telemetry to cited-evidence adapter. Created in the construction wave. |
| Bench | `bench/run_bench.sh` | Declared in Section 6. Not yet runnable. |
| Spec + criteria | `.evidence-build/openreplay-ux-harness/` | This wave's output. |

The demo app is itself vibecoded software. The harness eats its own dogfood: it
proves the loop on a real broken app before it is pointed at any production
app. The target-descriptor `repo` field is the only thing that changes to
retarget a real app later. The harness does not hardcode the demo app; the demo
app is just the first declared target.

## 4. The frustration taxonomy (cited, not invented)

Every frustration class below is declared by OpenReplay in the forked source.
The harness surfaces these; it does not author its own taxonomy.

| Issue type | OpenReplay name | Cited source (in `openreplay-fork/`) |
|------------|-----------------|--------------------------------------|
| `dead_click` | Dead Clicks | `backend/pkg/handlers/web/deadClick.go` (detector); `frontend/app/types/session/issue.ts:11` |
| `click_rage` | Click Rage | `backend/pkg/handlers/web/clickRage.go` (detector); `frontend/app/types/session/issue.ts:8` |
| `tap_rage` | Tap Rage | `frontend/app/types/session/issue.ts:10` |
| `mouse_thrashing` | Mouse Thrashing | `frontend/app/types/session/issue.ts:9` |
| `bad_request` | Bad Requests | `frontend/app/types/session/issue.ts:6` |
| `js_exception` | Errors | `frontend/app/types/session/issue.ts:5` |
| `crash` | Crashes | `frontend/app/types/session/issue.ts:7` |
| `incident` | Incidents | `frontend/app/types/session/issue.ts:12` |

Canonical enum: `openreplay-fork/frontend/app/types/session/issue.ts:3-13`.
The issues query surface the extractor reads:
`openreplay-fork/api/chalicelib/core/issues/issues_ch.py`.

## 5. Acceptance lanes (this wave declares them; the bench measures them)

Full cited form in `.evidence-build/openreplay-ux-harness/criteria.md`. Each
lane pairs one OpenReplay issue type with one reproducible trigger in the demo
app. Pre-PR the lane is RED (the frustration is present and counted by
OpenReplay). Post-PR the lane is GREEN (the count drops below threshold) with
no other lane regressed.

| Lane | Issue type | Demo-app trigger |
|------|-----------|------------------|
| lane-01-dead-click | `dead_click` | A styled element that looks clickable but has no handler. |
| lane-02-click-rage | `click_rage` | A submit control that gives no feedback for several seconds. |
| lane-03-bad-request | `bad_request` | A form POST that returns an error and surfaces nothing to the user. |
| lane-04-js-exception | `js_exception` | A render path that throws on a missing field. |
| lane-05-mouse-thrash | `mouse_thrashing` | A list that reflows under the cursor on scroll. |

Thresholds are declared in `criteria.md` and are read by the bench. They are
not encoded in the harness or in any persona.

## 6. Bench (declared, not yet runnable)

```
bench/run_bench.sh --window <session-window> --phase <pre|post>
```

Contract:

1. Boot `demo-app/` and the `openreplay-fork/` stack (tracker, backend, issues
   store).
2. Drive one scripted synthetic user session through every trigger in Section
   5 (Playwright, committed under `bench/sessions/`).
3. Wait for OpenReplay to ingest and classify the session.
4. Read back, per lane, the OpenReplay-declared issue count for that lane's
   `(issue_type, selector)` via the issues query surface.
5. Emit one row to `.evidence-build/openreplay-ux-harness/convergence.jsonl` in
   the evidence-build ledger schema (Schema B): `lane_judgement` per lane
   beginning `PASS` or `FAIL`, `lanes_passing_pre`, `lanes_passing_post`,
   `verdict`, `criteria_count`.

`--phase pre` establishes the baseline (every lane RED proves the frustration
is real and measured). `--phase post` after the PR is the score. The bench is
the only thing that turns a lane green. Nothing else may.

## 7. Loop wiring into /autonomous-build-harness

- `ledger_schema_id`: `evidence-build`. Criteria are cited from a real declared
  corpus (OpenReplay telemetry). The convergence ledger uses Schema B.
- `route_hint`: `self-build`. The demo app is an existing codebase with a
  declarative frustration-lane bench. Construction is bench-convergence, not
  greenfield. A wave routes to `jesus-loop` only if it needs structural
  reshape, with a generated non-default session id.
- `criteria_path`: `.evidence-build/openreplay-ux-harness/criteria.md`.
- `ledger_path`: `.evidence-build/openreplay-ux-harness/convergence.jsonl`.
- `bench`: `bench/run_bench.sh --phase post`.
- The conductor's own ledger:
  `~/.claude/skills/autonomous-build-harness/convergence-openreplay-ux-harness.jsonl`.
  It references composed run ids; it never overwrites the evidence-build
  ledger.
- Completion (SHIPPED) only when every declared lane is green, the falsifier
  VERDICT is PROMOTE, and no lane is failed or regressed. Judged over real
  fields, never a verdict-string compare.

## 8. Substrate-enables compliance

- The frustration taxonomy is OpenReplay's declaration, cited to source lines
  (Section 4). The harness does not author a "bad UX" rule set.
- Lanes are derived from telemetry clusters, not from a hand-written list of
  what good UX looks like.
- Thresholds live in `criteria.md` (a declared input), not baked into the
  harness or any persona.
- The DECIDE step is agent judgment over the read-model and the falsifier
  VERDICT. No script maps a verdict string to an action.
- `extractor/` surfaces only issue types present in the telemetry. A cluster
  with no OpenReplay-declared issue type is surfaced as unknown, never
  reclassified.

## 9. What this wave did and did not do

Did: forked and cloned OpenReplay, cited its real frustration taxonomy from the
fork source, produced this spec, the cited `criteria.md`, `spec.yaml`, the
declared (empty) convergence ledger, the L1 target-descriptor, the wave-record,
one conductor ledger row, and a decisions-log entry.

Did not: write `demo-app/`, `extractor/`, or `bench/run_bench.sh`. Did not run
a construction or verification wave. Did not commit anything. Construction is a
later `/autonomous-build-harness` invocation that reads this spec.
