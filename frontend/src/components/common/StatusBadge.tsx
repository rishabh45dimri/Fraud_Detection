import { CheckCircle2, AlertTriangle, CircleSlash, FlaskConical } from 'lucide-react'
import type { ReactNode } from 'react'

export function StatusBadge({ kind, children }: { kind: 'success' | 'warning' | 'danger' | 'neutral' | 'demo'; children: ReactNode }) {
  const Icon = kind === 'success' ? CheckCircle2 : kind === 'warning' ? AlertTriangle : kind === 'demo' ? FlaskConical : kind === 'danger' ? CircleSlash : null
  return <span className={`status-badge ${kind}`}>{Icon && <Icon size={13} />}{children}</span>
}
