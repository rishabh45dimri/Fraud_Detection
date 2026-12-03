import { useState } from 'react'
import type { ReactNode } from 'react'
import { useLocation } from 'react-router-dom'
import { Sidebar } from './Sidebar'
import { Header } from './Header'

export function PageLayout({ children }: { children: ReactNode }) {
  const [navOpen, setNavOpen] = useState(false)
  const location = useLocation()
  return <div className="app-shell"><Sidebar open={navOpen} onClose={() => setNavOpen(false)} /><div className="main-shell"><Header path={location.pathname} onMenu={() => setNavOpen(true)} /><main className="page-content">{children}</main><footer className="page-footer"><span>FraudShield AI · Educational prototype</span><span>Risk estimates are not guarantees</span></footer></div></div>
}
