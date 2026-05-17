# Lane-binding contract

This file is the 1:1 contract between bench lanes and demo-app surfaces.
A lane drives exactly one route, interacts with exactly one stable
`data-testid` selector, and expects exactly one OpenReplay issue type.

| lane id              | route          | selector                          | issue_type      |
|----------------------|----------------|-----------------------------------|-----------------|
| lane-01-dead-click   | `#/dead-click` | `[data-testid="dead-zone"]`       | `dead_click`    |
| lane-02-click-rage   | `#/click-rage` | `[data-testid="rage-submit"]`     | `click_rage`    |
| lane-03-bad-request  | `#/bad-request`| `[data-testid="bad-form-submit"]` | `bad_request`   |
| lane-04-js-exception | `#/js-exception`| `[data-testid="explode"]`        | `js_exception`  |
| lane-05-mouse-thrash | `#/mouse-thrash`| `[data-testid="thrash-list"]`    | `mouse_thrashing` |

## Routing

The app uses a tiny built-in hash router (no react-router dependency).
Routes are hash fragments: open `#/dead-click`, etc. The home route (`#/`
or no hash) lists all five with links.

## /api/always-500 (lane-03 dependency)

The `bad_request` lane POSTs to `/api/always-500`. The demo-app does NOT
implement this endpoint — it is a pure static build target. The bench
harness must supply a reverse proxy / middleware in front of the served
build that responds to `POST /api/always-500` with HTTP 500. Without it,
the fetch fails at the network layer, which still exercises the swallowed
error path (the component swallows both non-2xx and network errors), but a
true `bad_request` issue requires a real 500 response from the proxy.

## Tracker

`src/tracker.ts` embeds the real `@openreplay/tracker` (pinned `^18.0.0`,
matching the fork at `openreplay-fork/tracker/tracker` version 18.0.6).
`startTracking()` is called once at app mount in `src/main.tsx`. No
tracker messages are hand-authored — the library captures everything.
