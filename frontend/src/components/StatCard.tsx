import React from 'react'

interface StatCardProps {
  label: string
  value: string | number
  subtext?: string
  accent?: 'human' | 'drift' | 'controlled' | 'neutral'
}

const ACCENT_MAP = {
  human: 'border-l-[#4EA8DE]',
  drift: 'border-l-[#E09F3E]',
  controlled: 'border-l-[#52B788]',
  neutral: 'border-l-[#262B35]',
}

export const StatCard: React.FC<StatCardProps> = ({
  label,
  value,
  subtext,
  accent = 'neutral',
}) => (
  <div
    className={`bg-[#16191F] border border-[#262B35] border-l-2 ${ACCENT_MAP[accent]} rounded-sm p-4`}
  >
    <div className="text-[11px] uppercase tracking-wider text-[#9299A5] font-medium">
      {label}
    </div>
    <div className="mt-1.5 text-2xl font-mono-num font-semibold text-[#E6E8EC]">
      {value}
    </div>
    {subtext && <div className="mt-1 text-xs text-[#9299A5]">{subtext}</div>}
  </div>
)
