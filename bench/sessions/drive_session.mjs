// bench/sessions/drive_session.mjs
//
// Playwright session-driver SKELETON (jesus-loop "Land" seed).
//
// REQUIRES (none of which the Land step boots — this is a syntactic seed):
//   * a real OpenReplay backend booted (the 8-service footprint + redpanda
//     from bench/compose.bench.yaml) so the tracker has an ingest path
//   * the demo-app served (vite build) behind a proxy that answers
//     POST /api/always-500 -> HTTP 500 (lane-03 dependency, see
//     demo-app/src/triggers/LANES.md)
//   * a real tracker projectKey wired into demo-app/src/tracker.ts so the
//     scripted session is attributed to a project the issue-read query can
//     filter on (events.project_id / issues.project_id)
//
// This file MUST be syntactically valid (`node --check`). It is NOT run in
// Land — Playwright browsers may be absent and there is no backend yet.
//
// Lane -> route -> selector -> frustrating-interaction bindings. These are the
// 1:1 contract from demo-app/src/triggers/LANES.md, grounded in the real
// trigger component source. Each interaction is the exact gesture that should
// trip the REAL OpenReplay detector for that issue_type:
//
//   lane-01-dead-click   #/dead-click    [data-testid="dead-zone"]
//        -> click the button-styled div with NO handler 5x (dead clicks)
//   lane-02-click-rage   #/click-rage    [data-testid="rage-submit"]
//        -> click submit 6x within 1s (no feedback for 4000ms -> rage)
//   lane-03-bad-request  #/bad-request   [data-testid="bad-form-submit"]
//        -> submit the form; POST /api/always-500 returns 500, swallowed
//   lane-04-js-exception #/js-exception  [data-testid="explode"]
//        -> click "Show details"; child throws an uncaught runtime error
//   lane-05-mouse-thrash #/mouse-thrash  [data-testid="thrash-list"]
//        -> wheel-scroll the list while moving the cursor; item heights
//           oscillate, forcing erratic pointer correction (mouse thrashing)

import { chromium } from 'playwright'

// Base URL of the served demo-app. Overridable for the real Day-5 boot.
const BASE_URL = process.env.DEMO_APP_URL ?? 'http://localhost:4173'

// --- lane drivers ----------------------------------------------------------

async function laneDeadClick(page) {
  await page.goto(`${BASE_URL}/#/dead-click`)
  const zone = page.locator('[data-testid="dead-zone"]')
  await zone.waitFor({ state: 'visible' })
  for (let i = 0; i < 5; i++) {
    await zone.click()
    await page.waitForTimeout(150)
  }
}

async function laneClickRage(page) {
  await page.goto(`${BASE_URL}/#/click-rage`)
  const btn = page.locator('[data-testid="rage-submit"]')
  await btn.waitFor({ state: 'visible' })
  // 6 clicks well within 1s — the button gives no feedback for 4000ms.
  for (let i = 0; i < 6; i++) {
    await btn.click({ delay: 0 })
    await page.waitForTimeout(120)
  }
}

async function laneBadRequest(page) {
  await page.goto(`${BASE_URL}/#/bad-request`)
  const submit = page.locator('[data-testid="bad-form-submit"]')
  await submit.waitFor({ state: 'visible' })
  // The POST to /api/always-500 must return a real 500 from the bench proxy
  // for a true bad_request issue (see LANES.md). The component swallows it.
  await submit.click()
  await page.waitForTimeout(1000)
}

async function laneJsException(page) {
  await page.goto(`${BASE_URL}/#/js-exception`)
  const btn = page.locator('[data-testid="explode"]')
  await btn.waitFor({ state: 'visible' })
  // Clicking renders a child that reads an undefined nested field -> throws.
  await btn.click()
  await page.waitForTimeout(1000)
}

async function laneMouseThrash(page) {
  await page.goto(`${BASE_URL}/#/mouse-thrash`)
  const list = page.locator('[data-testid="thrash-list"]')
  await list.waitFor({ state: 'visible' })
  const box = await list.boundingBox()
  if (!box) throw new Error('thrash-list has no bounding box')
  const cx = box.x + box.width / 2
  const cy = box.y + box.height / 2
  // Scroll the list while jittering the cursor: item heights oscillate with
  // scrollTop, reflowing rows under the pointer (mouse thrashing).
  for (let i = 0; i < 20; i++) {
    await page.mouse.move(cx + ((i % 2) ? 14 : -14), cy + ((i % 3) ? 10 : -10))
    await page.mouse.wheel(0, 40)
    await page.waitForTimeout(60)
  }
}

const LANES = {
  'lane-01-dead-click': laneDeadClick,
  'lane-02-click-rage': laneClickRage,
  'lane-03-bad-request': laneBadRequest,
  'lane-04-js-exception': laneJsException,
  'lane-05-mouse-thrash': laneMouseThrash,
}

// --- entrypoint ------------------------------------------------------------
// TODO[day5]: the bench harness will call this with a real BASE_URL once the
// footprint is booted and the demo-app is served behind the /api proxy. It
// then waits for ingest and runs the ClickHouse issue-read query per lane.

async function main() {
  const only = process.argv[2] // optional single lane id
  const browser = await chromium.launch()
  const context = await browser.newContext()
  const page = await context.newPage()
  try {
    const entries = only ? [[only, LANES[only]]] : Object.entries(LANES)
    for (const [laneId, driver] of entries) {
      if (typeof driver !== 'function') {
        throw new Error(`unknown lane: ${laneId}`)
      }
      // eslint-disable-next-line no-console
      console.log(`[drive_session] ${laneId}`)
      await driver(page)
    }
  } finally {
    await context.close()
    await browser.close()
  }
}

// Only run when invoked directly (kept inert for `node --check` / imports).
if (import.meta.url === `file://${process.argv[1]}`) {
  main().catch((err) => {
    // eslint-disable-next-line no-console
    console.error(err)
    process.exit(1)
  })
}

export { LANES, main }
