import React, { useEffect, useRef } from 'react'
import { AnimatePresence, motion } from 'framer-motion'

export type PageId =
  | 'overview'
  | 'replication'
  | 'explorer'
  | 'sandbox'
  | 'methodology'
  | 'dataset'

const NAV_ITEMS: { id: PageId; label: string }[] = [
  { id: 'overview', label: 'Overview' },
  { id: 'replication', label: 'Paper comparison' },
  { id: 'explorer', label: 'Drift explorer' },
  { id: 'sandbox', label: 'Try your own text' },
  { id: 'methodology', label: 'How it works' },
  { id: 'dataset', label: 'Dataset' },
]

interface LayoutProps {
  activePage: PageId
  onNavigate: (page: PageId) => void
  children: React.ReactNode
}

export const Layout: React.FC<LayoutProps> = ({ activePage, onNavigate, children }) => {
  const progressRef = useRef<HTMLDivElement>(null)
  const mainRef = useRef<HTMLElement>(null)

  useEffect(() => {
    const updateProgress = () => {
      const bar = progressRef.current
      if (!bar) return
      const doc = document.documentElement
      const scrollable = doc.scrollHeight - doc.clientHeight
      const ratio = scrollable > 0 ? Math.min(1, Math.max(0, window.scrollY / scrollable)) : 0
      bar.style.transform = `scaleX(${ratio})`
    }
    updateProgress()
    window.addEventListener('scroll', updateProgress, { passive: true })
    window.addEventListener('resize', updateProgress, { passive: true })
    return () => {
      window.removeEventListener('scroll', updateProgress)
      window.removeEventListener('resize', updateProgress)
    }
  }, [activePage])

  useEffect(() => {
    const root = mainRef.current
    if (!root || typeof IntersectionObserver === 'undefined') return

    const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches
    const sections = Array.from(root.querySelectorAll('section'))

    if (reduced) {
      sections.forEach((sec) => sec.classList.add('in'))
      return
    }

    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.classList.add('in')
            observer.unobserve(entry.target)
          }
        })
      },
      { threshold: 0.06 }
    )

    sections.forEach((sec) => {
      sec.classList.add('reveal')
      observer.observe(sec)
    })

    // Re-observe dynamically rendered sections after async API data arrives
    const mut = new MutationObserver(() => {
      root.querySelectorAll('section:not(.reveal)').forEach((sec) => {
        sec.classList.add('reveal')
        observer.observe(sec)
      })
    })
    mut.observe(root, { childList: true, subtree: true })

    return () => {
      observer.disconnect()
      mut.disconnect()
    }
  }, [activePage])

  return (
    <div className="min-h-screen bg-[#0D0F12] text-[#E6E8EC]">
      <div id="scroll-progress" ref={progressRef} aria-hidden="true" />
      <div className="max-w-[760px] mx-auto px-5 py-8">
        <header className="pb-6 border-b border-[#262B35]">
          <div className="text-sm font-medium text-[#E6E8EC]">Linguistic Drift</div>
          <nav className="mt-3 flex flex-wrap gap-x-5 gap-y-2 text-sm">
            {NAV_ITEMS.map(({ id, label }) => {
              const active = activePage === id
              return (
                <button
                  key={id}
                  onClick={() => onNavigate(id)}
                  className={`cursor-pointer transition-colors duration-200 ${
                    active
                      ? 'text-[#E6E8EC] underline underline-offset-4'
                      : 'text-[#9299A5] hover:text-[#E6E8EC]'
                  }`}
                >
                  {label}
                </button>
              )
            })}
          </nav>
        </header>

        <main ref={mainRef} className="py-8">
          <AnimatePresence mode="wait">
            <motion.div
              key={activePage}
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -6 }}
              transition={{ duration: 0.22, ease: 'easeOut' }}
            >
              {children}
            </motion.div>
          </AnimatePresence>
        </main>

        <footer className="pt-6 border-t border-[#262B35] text-xs text-[#9299A5] space-y-1">
          <p>
            This page was made fully by AI for your convenience; everything else was done and displayed by Shaheer Mansoor, Rakan Qasrawi, &amp; Shiv Chandra.
          </p>
          <p>
            Reference paper:{' '}
            <a
              href="https://arxiv.org/pdf/2603.18161"
              target="_blank"
              rel="noreferrer"
              className="text-[#4EA8DE] underline underline-offset-4 transition-colors duration-200 hover:text-[#E6E8EC]"
            >
              https://arxiv.org/pdf/2603.18161
            </a>
          </p>
        </footer>
      </div>
    </div>
  )
}
