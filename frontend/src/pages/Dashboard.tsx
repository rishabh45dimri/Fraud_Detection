import { useQuery } from '@tanstack/react-query'
import { Activity, AlertOctagon, CheckCircle2, Percent, IndianRupee, ShieldCheck, ArrowUpRight, TrendingUp } from 'lucide-react'
import { metricsService } from '../services/metricsService'
import { transactionService } from '../services/transactionService'
import { modelService } from '../services/modelService'
import { useAppMode } from '../context/AppModeContext'
import { MetricCard } from '../components/dashboard/MetricCard'
import { RecentTransactions } from '../components/dashboard/RecentTransactions'
import { DashboardCharts } from '../components/dashboard/DashboardCharts'
import { EmptyState, ErrorState, LoadingState } from '../components/common/StatePanel'
import { StatusBadge } from '../components/common/StatusBadge'
import { Link } from 'react-router-dom'

export default function Dashboard() {
  const { demoMode } = useAppMode()
  const metrics = useQuery({ queryKey: ['dashboard-metrics', demoMode], queryFn: () => demoMode ? metricsService.demo() : metricsService.dashboard() })
  const transactions = useQuery({ queryKey: ['transactions-recent', demoMode], queryFn: async () => demoMode ? (await transactionService.demo()).items : (await transactionService.list({ page: 1, per_page: 200 })).items })
  const model = useQuery({ queryKey: ['model-status'], queryFn: modelService.status, retry: 0 })

  return <div className="page-stack">
    {demoMode && <div className="demo-notice"><StatusBadge kind="demo">DEMO MODE</StatusBadge><span>Showing fixed illustrative samples only. These are not real transactions or predictions from a trained model.</span></div>}
    <section className="welcome-row"><div><div className="eyebrow">OVERVIEW</div><h2>Transaction intelligence at a glance</h2><p>Monitor transaction decisions, model readiness and risk operations.</p></div><Link to="/analyze" className="primary-button">Analyze transaction <ArrowUpRight size={16} /></Link></section>
    {metrics.isLoading ? <LoadingState label="Loading dashboard metrics…" /> : metrics.isError ? <ErrorState message="Could not load dashboard metrics. Check that the backend is running." /> : metrics.data && <>
      <section className="metric-grid">
        <MetricCard label="Transactions analyzed" value={metrics.data.total_transactions.toLocaleString()} detail={demoMode ? 'Illustrative demo records' : 'Persisted real model predictions'} icon={Activity} tone="blue" />
        <MetricCard label="Flagged for review" value={metrics.data.flagged_transactions.toLocaleString()} detail="Model decision at applied threshold" icon={AlertOctagon} tone="red" />
        <MetricCard label="Predicted allow" value={metrics.data.predicted_allow_transactions.toLocaleString()} detail="Allowed by the configured threshold" icon={CheckCircle2} tone="green" />
        <MetricCard label="Flagged percentage" value={`${metrics.data.flagged_percentage.toFixed(1)}%`} detail="Flagged ÷ analyzed transactions" icon={Percent} tone="amber" />
      </section>
      <section className="dashboard-grid">
        <div className="panel insight-panel"><div className="panel-heading"><div><h3>Risk operations</h3><p>What the current records can tell you</p></div><div className="panel-icon"><TrendingUp size={17} /></div></div><div className="insight-number">{metrics.data.total_transactions ? `${metrics.data.flagged_percentage.toFixed(1)}%` : '—'}</div><div className="insight-label">of analyzed transactions were flagged</div><div className="progress-track"><div className="progress-fill" style={{ width: `${Math.min(metrics.data.flagged_percentage, 100)}%` }} /></div><div className="insight-foot"><span>Flagged records</span><strong>{metrics.data.flagged_transactions}</strong></div><div className="insight-foot"><span>Predicted allow</span><strong>{metrics.data.predicted_allow_transactions}</strong></div></div>
        <div className="panel model-panel"><div className="panel-heading"><div><h3>Model status</h3><p>Real prediction availability</p></div><ShieldCheck size={19} className="muted-icon" /></div>{model.data?.available ? <><StatusBadge kind="success">MODEL READY</StatusBadge><h4>{model.data.model_name}</h4><p className="model-copy">Version {model.data.model_version || 'not specified'} · {model.data.model_type}</p><div className="model-feature-count">{model.data.feature_schema?.features?.length || 0} required feature definitions</div></> : <><StatusBadge kind="warning">MODEL UNAVAILABLE</StatusBadge><p className="model-copy">{model.data?.status_message || 'Unable to read model status. Verify backend connectivity.'}</p><Link className="text-link" to="/settings">View integration guide <ArrowUpRight size={14} /></Link></>}</div>
      </section>
      <div className="note-line"><IndianRupee size={15} /><span>{metrics.data.loss_metrics_note}</span></div>
      {transactions.isLoading ? <LoadingState label="Loading recent transactions…" /> : transactions.isError ? <ErrorState message="Could not load transactions." /> : transactions.data?.length ? <><DashboardCharts rows={transactions.data} /><RecentTransactions rows={transactions.data.slice(0, 6)} /></> : <div className="panel"><EmptyState title="No transactions yet" description="Once your trained model is configured and a transaction is analyzed, real prediction records will appear here." /></div>}
    </>}
  </div>
}
