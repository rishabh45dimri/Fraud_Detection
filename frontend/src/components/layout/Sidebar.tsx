import { NavLink } from 'react-router-dom'
import { LayoutDashboard, ScanSearch, ListFilter, Gauge, SlidersHorizontal, Settings, ShieldCheck, X } from 'lucide-react'

const links = [
  { to: '/', label: 'Dashboard', icon: LayoutDashboard, end: true },
  { to: '/analyze', label: 'Analyze transaction', icon: ScanSearch },
  { to: '/transactions', label: 'Transaction history', icon: ListFilter },
  { to: '/model-performance', label: 'Model performance', icon: Gauge },
  { to: '/cost-optimizer', label: 'Cost optimizer', icon: SlidersHorizontal },
  { to: '/settings', label: 'Settings', icon: Settings },
]

export function Sidebar({ open, onClose }: { open: boolean; onClose: () => void }) {
  return <>
    {open && <button className="mobile-scrim" onClick={onClose} aria-label="Close navigation" />}
    <aside className={`sidebar ${open ? 'sidebar-open' : ''}`}>
      <div className="brand-row"><div className="brand-mark"><ShieldCheck size={21} /></div><div><div className="brand-name">FraudShield<span>AI</span></div><div className="brand-caption">TRANSACTION INTELLIGENCE</div></div><button className="icon-button sidebar-close" onClick={onClose}><X size={18} /></button></div>
      <div className="nav-label">WORKSPACE</div>
      <nav className="side-nav">{links.map(({ to, label, icon: Icon, end }) => <NavLink key={to} to={to} end={end} onClick={onClose} className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}><Icon size={18} /><span>{label}</span>{label === 'Analyze transaction' && <span className="nav-dot" />}</NavLink>)}</nav>
      <div className="sidebar-bottom"><div className="shield-mini"><ShieldCheck size={17} /><span>Security workspace</span></div><p>Educational prototype<br />No real payments processed</p><div className="version-label">VERSION 1.0.0</div></div>
    </aside>
  </>
}
