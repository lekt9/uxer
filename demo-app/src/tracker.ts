import Tracker from '@openreplay/tracker'

// The REAL OpenReplay tracker, embedded. No hand-authored messages — the
// tracker library captures everything itself once started.
const tracker = new Tracker({
  projectKey: import.meta.env.VITE_OR_PROJECT_KEY ?? 'demo',
  ingestPoint: import.meta.env.VITE_OR_INGEST ?? 'http://localhost:8080/ingest',
  __DISABLE_SECURE_MODE: true,
})

export function startTracking() {
  tracker.start({ userID: 'demo-user' })
}

export default tracker
