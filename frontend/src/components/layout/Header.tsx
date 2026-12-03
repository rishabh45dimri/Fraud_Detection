import { Menu, Radio, FlaskConical, CircleSlash } from 'lucide-react'
import { useQuery } from '@tanstack/react-query'
import { modelService } from '../../services/modelService'
import { api } from '../../services/api'
import { useAppMode } from '../../context/AppModeContext'

const titles: Record<string, string> = {
  '/': 'Dashboard', '/analyze': 'Analyze transaction', '/transactions': 'Transaction history',
  '/model-performance': 'Model performance', '/cost-optimizer': 'Cost optimizer', '/settings': 'Settings',
}

export function Header({ path, onMenu }: { path: string; onMenu: () => void }) {
  const { demoMode, setDemoMode } = useAppMode()
  const model = useQuery({ queryKey: ['model-status'], queryFn: modelService.status, retry: 0 })
  const health = useQuery({ queryKey: ['health'], queryFn: async () => (await api.get('/health')).data, retry: 0, refetchInterval: 30000 })
  const title = titles[path] || 'FraudShield AI'
  return <header className="topbar">
    <div className="topbar-left"><button className="icon-button menu-button" onClick={onMenu} aria-label="Open navigation"><Menu size={20} /></button><div><div className="eyebrow">RISK MONITORING / {title.toUpperCase()}</div><h1>{title}</h1></div></div>
    <div className="topbar-actions">
      <span className={`connection-pill ${health.data?.status === 'ok' ? 'api-connected' : 'api-disconnected'}`}><Radio size={14} /><span>{health.data?.status === 'ok' ? 'API connected' : 'API offline'}</span><i className="pulse-dot" /></span>
      {model.data?.available ? <span className="model-pill online"><span className="tiny-dot" />Model online</span> : <span className="model-pill offline"><CircleSlash size={13} />Model unavailable</span>}
      <button className={`demo-toggle ${demoMode ? 'selected' : ''}`} onClick={() => setDemoMode(!demoMode)} title="Switch between real records and labelled illustrative demo data"><FlaskConical size={14} />{demoMode ? 'Demo on' : 'Demo preview'}</button>
    </div>
  </header>
}
