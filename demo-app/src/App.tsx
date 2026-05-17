import { useEffect, useState } from 'react'
import { DeadClickTrigger } from './triggers/DeadClickTrigger'
import { ClickRageTrigger } from './triggers/ClickRageTrigger'
import { BadRequestTrigger } from './triggers/BadRequestTrigger'
import { JsExceptionTrigger } from './triggers/JsExceptionTrigger'
import { MouseThrashTrigger } from './triggers/MouseThrashTrigger'

// Tiny hash router — no react-router dependency. Each trigger lives on its
// own hash route so a bench lane binds 1:1 to a route + selector.
const ROUTES: Record<string, { label: string; el: () => JSX.Element }> = {
  '/dead-click': { label: 'Dead Click (lane-01-dead-click)', el: () => <DeadClickTrigger /> },
  '/click-rage': { label: 'Click Rage (lane-02-click-rage)', el: () => <ClickRageTrigger /> },
  '/bad-request': { label: 'Bad Request (lane-03-bad-request)', el: () => <BadRequestTrigger /> },
  '/js-exception': { label: 'JS Exception (lane-04-js-exception)', el: () => <JsExceptionTrigger /> },
  '/mouse-thrash': { label: 'Mouse Thrash (lane-05-mouse-thrash)', el: () => <MouseThrashTrigger /> },
}

function useHashRoute(): string {
  const [hash, setHash] = useState(() => window.location.hash.slice(1) || '/')
  useEffect(() => {
    const onChange = () => setHash(window.location.hash.slice(1) || '/')
    window.addEventListener('hashchange', onChange)
    return () => window.removeEventListener('hashchange', onChange)
  }, [])
  return hash
}

function Home() {
  return (
    <main style={{ fontFamily: 'system-ui, sans-serif', padding: 32, maxWidth: 640 }}>
      <h1>OpenReplay UX-Fragile Demo</h1>
      <p>Each route below is a deliberately frustration-inducing surface.</p>
      <ul data-testid="trigger-index">
        {Object.entries(ROUTES).map(([path, { label }]) => (
          <li key={path} style={{ margin: '8px 0' }}>
            <a href={`#${path}`}>{label}</a>
          </li>
        ))}
      </ul>
    </main>
  )
}

export function App() {
  const route = useHashRoute()
  const match = ROUTES[route]
  return (
    <div>
      {route !== '/' && (
        <nav style={{ fontFamily: 'system-ui, sans-serif', padding: '12px 32px' }}>
          <a href="#/">← Home</a>
        </nav>
      )}
      {match ? match.el() : <Home />}
    </div>
  )
}
