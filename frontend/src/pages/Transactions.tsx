import { useState } from 'react'
import { Link } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { Download, Search, ChevronLeft, ChevronRight } from 'lucide-react'
import { transactionService } from '../services/transactionService'
import { useAppMode } from '../context/AppModeContext'
import { EmptyState, ErrorState, LoadingState } from '../components/common/StatePanel'
import { StatusBadge } from '../components/common/StatusBadge'
import { api } from '../services/api'

export default function Transactions() {
  const { demoMode } = useAppMode()
  const [search, setSearch] = useState('')
  const [decision, setDecision] = useState('')
  const [page, setPage] = useState(1)
  const query = useQuery({ queryKey: ['transactions', demoMode, search, decision, page], queryFn: async () => demoMode ? { items: (await transactionService.demo()).items.filter(row => (!search || row.id.toLowerCase().includes(search.toLowerCase())) && (!decision || row.decision === decision)), total: 5, page: 1, per_page: 50, pages: 1 } : transactionService.list({ page, per_page: 15, search: search || undefined, decision: decision || undefined }) })
  const download = async () => {
    const response = await api.get('/transactions/export.csv', { responseType: 'blob' })
    const url = URL.createObjectURL(response.data); const anchor = document.createElement('a'); anchor.href = url; anchor.download = 'fraudshield-transactions.csv'; anchor.click(); URL.revokeObjectURL(url)
  }
  return <div className="page-stack"><section className="welcome-row"><div><div className="eyebrow">MONITORING</div><h2>Transaction history</h2><p>Review persisted model predictions and their applied thresholds.</p></div><button className="secondary-button" onClick={download} disabled={demoMode}><Download size={15} />Export CSV</button></section>
    {demoMode && <div className="demo-notice"><StatusBadge kind="demo">DEMO MODE</StatusBadge><span>These fixed records are illustrative and are not saved in the real transaction database. CSV export is disabled in demo mode.</span></div>}
    <div className="panel"><div className="filter-bar"><label className="search-field"><Search size={16} /><input value={search} onChange={e => { setSearch(e.target.value); setPage(1) }} placeholder="Search transaction ID" /></label><select value={decision} onChange={e => { setDecision(e.target.value); setPage(1) }}><option value="">All decisions</option><option value="ALLOW">Allow</option><option value="FLAG_FOR_REVIEW">Flag for review</option></select><span className="result-count">{query.data?.total ?? 0} records</span></div>
      {query.isLoading ? <LoadingState /> : query.isError ? <ErrorState message="Unable to load transaction history." /> : query.data?.items.length ? <><div className="table-wrap"><table><thead><tr><th>Transaction ID</th><th>Amount</th><th>Type</th><th>Risk score</th><th>Threshold</th><th>Decision</th><th>Timestamp</th></tr></thead><tbody>{query.data.items.map(row => <tr key={row.id}><td className="mono">{demoMode ? row.id : <Link className="text-link" to={`/transactions/${row.id}`}>{row.id}</Link>}</td><td>{row.amount == null ? '—' : `₹${row.amount.toLocaleString('en-IN')}`}</td><td>{row.transaction_type || '—'}</td><td><strong className={row.fraud_probability >= row.threshold ? 'risk-high' : 'risk-low'}>{(row.fraud_probability * 100).toFixed(1)}%</strong></td><td>{(row.threshold * 100).toFixed(0)}%</td><td><StatusBadge kind={row.decision === 'ALLOW' ? 'success' : 'danger'}>{row.decision === 'ALLOW' ? 'Allow' : 'Flag for review'}</StatusBadge></td><td className="muted-cell">{new Date(row.prediction_timestamp || row.timestamp || '').toLocaleString()}</td></tr>)}</tbody></table></div>{!demoMode && <div className="pagination"><span>Page {query.data.page} of {Math.max(query.data.pages, 1)}</span><div><button className="icon-button" onClick={() => setPage(value => Math.max(1, value - 1))} disabled={page <= 1}><ChevronLeft size={17} /></button><button className="icon-button" onClick={() => setPage(value => Math.min(query.data!.pages, value + 1))} disabled={page >= query.data.pages}><ChevronRight size={17} /></button></div></div>}</> : <EmptyState title="No transactions found" description={demoMode ? 'Change the filters to see the illustrative sample rows.' : 'Real prediction records will appear here after a trained model is configured and transactions are analyzed.'} />}
    </div></div>
}
