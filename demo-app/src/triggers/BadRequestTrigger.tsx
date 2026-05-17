import { useState } from 'react'

// lane-03-bad-request / issue_type: bad_request
// Submitting POSTs to /api/always-500 and SWALLOWS the non-2xx response.
// No error is ever surfaced to the user.
export function BadRequestTrigger() {
  const [name, setName] = useState('')

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault()
    try {
      const res = await fetch('/api/always-500', { method: 'POST' })
      // Non-2xx is intentionally swallowed — no UI surfaced.
      void res
    } catch {
      // Network error also swallowed.
    }
  }

  return (
    <main style={{ fontFamily: 'system-ui, sans-serif', padding: 32 }}>
      <h2>Save profile</h2>
      <form onSubmit={handleSubmit}>
        <input
          value={name}
          onChange={(e) => setName(e.target.value)}
          placeholder="Your name"
          style={{ padding: 8, marginRight: 8 }}
        />
        <button
          data-testid="bad-form-submit"
          type="submit"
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
          Save
        </button>
      </form>
    </main>
  )
}
