// lane-01-dead-click / issue_type: dead_click
// A div that looks exactly like a primary button (pointer cursor, button
// affordance) but has NO onClick handler. Clicking it does nothing.
export function DeadClickTrigger() {
  return (
    <main style={{ fontFamily: 'system-ui, sans-serif', padding: 32 }}>
      <h2>Confirm your order</h2>
      <div
        data-testid="dead-zone"
        role="button"
        tabIndex={0}
        style={{
          display: 'inline-block',
          padding: '12px 24px',
          background: '#2563eb',
          color: 'white',
          borderRadius: 8,
          fontWeight: 600,
          cursor: 'pointer',
          userSelect: 'none',
        }}
      >
        Place order
      </div>
    </main>
  )
}
