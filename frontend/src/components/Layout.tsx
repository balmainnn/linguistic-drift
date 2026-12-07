import React from 'react'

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
  return (
    <div className="min-h-screen bg-[#0D0F12] text-[#E6E8EC]">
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
                  className={`cursor-pointer transition-colors ${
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

        <main className="py-8">{children}</main>
      </div>
    </div>
  )
}
