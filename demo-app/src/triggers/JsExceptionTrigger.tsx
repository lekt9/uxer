import { useState } from 'react'

// lane-04-js-exception / issue_type: js_exception
// Clicking the button renders a child that reads a deliberately-undefined
// nested field and throws an uncaught runtime error.
type Maybe = { profile?: { address?: { city?: string } } }

function Exploder() {
  const data = {} as Maybe
  // @ts-expect-error — deliberate undefined nested access that throws at runtime
  const city: string = data.profile.address.city
  return <span>{city}</span>
}

export function JsExceptionTrigger() {
  const [explode, setExplode] = useState(false)

  return (
    <main style={{ fontFamily: 'system-ui, sans-serif', padding: 32 }}>
      <h2>Load account details</h2>
      <button
        data-testid="explode"
        onClick={() => setExplode(true)}
        style={{
          padding: '12px 24px',
          background: '#2563eb',
          color: 'white',
          border: 'none',
          borderRadius: 8,
          fontWeight: 600,
          cursor: 'pointer',
        }}
      >
        Show details
      </button>
      {explode && <Exploder />}
    </main>
  )
}
