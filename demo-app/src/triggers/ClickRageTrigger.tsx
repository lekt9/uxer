import { useState } from 'react'

// lane-02-click-rage / issue_type: click_rage
// The Submit button sets state but shows NO spinner and does NOT disable
// itself for 4000ms, then silently resolves. Invites repeated rage clicks.
export function ClickRageTrigger() {
  const [, setPending] = useState(false)

  function handleClick() {
    setPending(true)
    setTimeout(() => setPending(false), 4000)
  }

  return (
    <main style={{ fontFamily: 'system-ui, sans-serif', padding: 32 }}>
      <h2>Submit your application</h2>
      <button
        data-testid="rage-submit"
        onClick={handleClick}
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
        Submit
      </button>
    </main>
  )
}
