import { Link } from 'react-router-dom'
import { ArrowUpRight } from 'lucide-react'
import type { Transaction } from '../../types'
import { StatusBadge } from '../common/StatusBadge'

export function RecentTransactions({ rows }: { rows: Transaction[] }) {
  return <div className="panel table-panel"><div className="panel-heading"><div><h3>Recent transactions</h3><p>Latest analyzed records</p></div><Link className="text-link" to="/transactions">View all <ArrowUpRight size={14} /></Link></div>
    <div className="table-wrap"><table><thead><tr><th>Transaction ID</th><th>Amount</th><th>Type</th><th>Risk score</th><th>Decision</th><th>Time</th></tr></thead><tbody>{rows.map(row => <tr key={row.id}><td className="mono"><Link to={`/transactions/${row.id}`} className="text-link">{row.id}</Link></td><td>{row.amount == null ? '—' : `₹${row.amount.toLocaleString('en-IN')}`}</td><td>{row.transaction_type || '—'}</td><td><span className={`risk-text ${row.fraud_probability >= row.threshold ? 'risk-high' : 'risk-low'}`}>{(row.fraud_probability * 100).toFixed(1)}%</span></td><td><StatusBadge kind={row.decision === 'ALLOW' ? 'success' : 'danger'}>{row.decision === 'ALLOW' ? 'Allow' : 'Flag for review'}</StatusBadge></td><td className="muted-cell">{new Date(row.prediction_timestamp || row.timestamp || '').toLocaleString()}</td></tr>)}</tbody></table></div>
  </div>
}
