import { Link, useParams } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { ArrowLeft, FileText } from 'lucide-react'
import { transactionService } from '../services/transactionService'
import { LoadingState, ErrorState } from '../components/common/StatePanel'
import { StatusBadge } from '../components/common/StatusBadge'
import { useAppMode } from '../context/AppModeContext'

export default function TransactionDetails() {
  const { id = '' } = useParams()
  const { demoMode } = useAppMode()
  const query = useQuery({ queryKey: ['transaction', id], queryFn: () => transactionService.get(id), enabled: !demoMode && !!id })
  return <div className="page-stack"><section className="welcome-row"><div><div className="eyebrow">TRANSACTION RECORD</div><h2>Transaction details</h2><p>Inspect stored input metadata and model decision details.</p></div><Link to="/transactions" className="secondary-button"><ArrowLeft size={15} />Back to history</Link></section>
    {demoMode ? <div className="panel"><p className="muted-copy">Open a record from real transaction history to inspect its stored feature payload. Demo examples are read-only and not stored in the database.</p></div> : query.isLoading ? <LoadingState /> : query.isError ? <ErrorState message="Transaction not found or backend is unavailable." /> : query.data && <div className="panel"><div className="result-heading"><div><div className="eyebrow">{query.data.id}</div><h3>Analysis record</h3></div><StatusBadge kind={query.data.decision === 'ALLOW' ? 'success' : 'danger'}>{query.data.decision}</StatusBadge></div><div className="detail-grid">{[['Amount', query.data.amount == null ? '—' : `₹${query.data.amount.toLocaleString('en-IN')}`], ['Type', query.data.transaction_type || '—'], ['Risk score', `${(query.data.fraud_probability * 100).toFixed(2)}%`], ['Threshold', `${(query.data.threshold * 100).toFixed(2)}%`], ['Model', query.data.model_name || '—'], ['Model version', query.data.model_version || '—'], ['Prediction mode', query.data.prediction_mode || '—'], ['Timestamp', new Date(query.data.prediction_timestamp || '').toLocaleString()]].map(([label,value]) => <div key={label}><span>{label}</span><strong>{value}</strong></div>)}</div><h3 className="feature-json-title"><FileText size={16}/> Submitted model features</h3><pre className="json-preview">{JSON.stringify(query.data.features, null, 2)}</pre><p className="disclaimer">Risk score represents the model's estimated probability and is not a guarantee of fraud.</p></div>}
  </div>
}
