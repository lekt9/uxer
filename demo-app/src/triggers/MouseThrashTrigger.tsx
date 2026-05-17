import { useEffect, useRef, useState } from 'react'

// lane-05-mouse-thrash / issue_type: mouse_thrashing
// A long list whose item heights change on scroll, causing reflow under the
// cursor so the pointer keeps landing on a different item than intended.
export function MouseThrashTrigger() {
  const [scrollTop, setScrollTop] = useState(0)
  const ref = useRef<HTMLDivElement>(null)

  useEffect(() => {
    const el = ref.current
    if (!el) return
    const onScroll = () => setScrollTop(el.scrollTop)
    el.addEventListener('scroll', onScroll)
    return () => el.removeEventListener('scroll', onScroll)
  }, [])

  const items = Array.from({ length: 60 }, (_, i) => i)

  return (
    <main style={{ fontFamily: 'system-ui, sans-serif', padding: 32 }}>
      <h2>Browse results</h2>
      <div
        ref={ref}
        data-testid="thrash-list"
        style={{ height: 320, overflowY: 'auto', border: '1px solid #ccc' }}
      >
        {items.map((i) => {
          // Height oscillates with scroll position — every scroll reflows the
          // list under the cursor.
          const h = 40 + (((i + Math.floor(scrollTop / 10)) % 5) * 24)
          return (
            <div
              key={i}
              style={{
                height: h,
                lineHeight: `${h}px`,
                paddingLeft: 12,
                borderBottom: '1px solid #eee',
                background: i % 2 ? '#f8f8f8' : 'white',
              }}
            >
              Result row {i + 1}
            </div>
          )
        })}
      </div>
    </main>
  )
}
