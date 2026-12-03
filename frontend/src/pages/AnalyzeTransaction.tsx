import { useMemo, useState } from 'react'
import type { FormEvent, CSSProperties } from 'react'
import { useMutation, useQuery } from '@tanstack/react-query'
import { AlertTriangle, ArrowRight, Clock, Info, RotateCcw, ShieldCheck } from 'lucide-react'
import { modelService } from '../services/modelService'
import { getErrorMessage } from '../services/api'
import { StatusBadge } from '../components/common/StatusBadge'
import { LoadingState } from '../components/common/StatePanel'
import type { FeatureDefinition, PredictionResult } from '../types'
import { useAppMode } from '../context/AppModeContext'

const FIELD_LABELS: Record<string, { label: string; hint?: string; placeholder?: string }> = {
  amount: {
    label: 'Transaction amount (₹)',
    hint: 'Must be greater than 0',
    placeholder: 'e.g. 25000',
  },
  type: {
    label: 'Transaction type',
    hint: 'Category from the PaySim payment schema',
  },
  oldbalanceOrg: {
    label: "Sender's available balance before transaction (₹)",
    hint: 'Simulation input (normally retrieved from the bank account ledger)',
    placeholder: 'e.g. 25000',
  },
}

const TYPE_LABELS: Record<string, string> = {
  TRANSFER: 'TRANSFER — Account-to-account transfer',
  CASH_OUT: 'CASH_OUT — Cash withdrawal / payout',
  PAYMENT: 'PAYMENT — Merchant or bill payment',
  CASH_IN: 'CASH_IN — Cash deposit',
  DEBIT: 'DEBIT — Direct debit',
}

const SAMPLE_PRESETS: Array<{ label: string; values: Record<string, unknown> }> = [
  { label: 'High-risk transfer', values: { amount: 250000, type: 'TRANSFER', oldbalanceOrg: 250000 } },
  { label: 'Suspicious cash-out', values: { amount: 50000, type: 'CASH_OUT', oldbalanceOrg: 100000 } },
  { label: 'Normal payment', values: { amount: 5000, type: 'PAYMENT', oldbalanceOrg: 120000 } },
]

function getRiskCategory(probability: number, threshold: number): { label: 'LOW RISK' | 'SUSPICIOUS' | 'HIGH RISK'; badge: 'success' | 'warning' | 'danger' } {
  const suspiciousFloor = Math.min(threshold * 0.5, 0.25)
  if (probability >= Math.max(threshold, 0.7)) {
    return { label: 'HIGH RISK', badge: 'danger' }
  }
  if (probability >= suspiciousFloor || probability >= threshold) {
    return { label: 'SUSPICIOUS', badge: 'warning' }
  }
  return { label: 'LOW RISK', badge: 'success' }
}

export default function AnalyzeTransaction() {
  const { demoMode } = useAppMode()
  const model = useQuery({ queryKey: ['model-status'], queryFn: modelService.status, retry: 0 })
  const [features, setFeatures] = useState<Record<string, unknown>>({})
  const [result, setResult] = useState<PredictionResult | null>(null)
  const [submittedInput, setSubmittedInput] = useState<{ amount?: number; type?: string } | null>(null)
  const [error, setError] = useState('')
  const schema = model.data?.feature_schema?.features || []
  const mutation = useMutation({
    mutationFn: modelService.predict,
    onSuccess: data => {
      setResult(data)
      setError('')
    },
    onError: err => {
      setResult(null)
      setError(getErrorMessage(err))
    },
  })

  const updateFeature = (definition: FeatureDefinition, value: string) => {
    setFeatures(current => {
      const next = { ...current }
      if (value === '') delete next[definition.name]
      else if (['number', 'float', 'integer'].includes(definition.type || 'number')) next[definition.name] = Number(value)
      else if (definition.type === 'boolean') next[definition.name] = value === 'true'
      else next[definition.name] = value
      return next
    })
  }

  const applyPreset = (values: Record<string, unknown>) => {
    const allowed = new Set(schema.map(item => item.name))
    const filtered: Record<string, unknown> = {}
    for (const [key, val] of Object.entries(values)) {
      if (allowed.has(key)) filtered[key] = val
    }
    setFeatures(filtered)
    setResult(null)
    setError('')
  }

  const missing = useMemo(
    () => schema.filter(item => item.required !== false && (features[item.name] === undefined || features[item.name] === '')).map(item => item.name),
    [schema, features],
  )

  const submit = (event: FormEvent) => {
    event.preventDefault()
    setResult(null)
    setError('')
    if (missing.length) {
      const missingLabels = missing.map(name => FIELD_LABELS[name]?.label || name)
      setError(`Complete all required fields: ${missingLabels.join(', ')}`)
      return
    }
    const rawAmount = features.amount
    if (typeof rawAmount === 'number' && (!Number.isFinite(rawAmount) || rawAmount <= 0)) {
      setError('Transaction amount must be a positive number greater than 0.')
      return
    }
    const rawBalance = features.oldbalanceOrg
    if (typeof rawBalance === 'number' && (!Number.isFinite(rawBalance) || rawBalance < 0)) {
      setError("Sender's available balance cannot be negative.")
      return
    }
    const numericAmount = typeof rawAmount === 'number' ? rawAmount : undefined
    const txType = typeof features.type === 'string' ? features.type : undefined
    setSubmittedInput({ amount: numericAmount, type: txType })
    mutation.mutate({
      features,
      ...(numericAmount !== undefined ? { amount: numericAmount } : {}),
      ...(txType !== undefined ? { transaction_type: txType } : {}),
    })
  }

  const riskCategory = result ? getRiskCategory(result.fraud_probability, result.threshold) : null
  const displayAmount = result?.amount ?? submittedInput?.amount
  const displayType = result?.transaction_type ?? submittedInput?.type

  return (
    <div className="page-stack">
      <section className="welcome-row">
        <div>
          <div className="eyebrow">LIVE ANALYSIS</div>
          <h2>Analyze a transaction</h2>
          <p>Enter only the minimal transaction details required by the trained PaySim fraud model.</p>
        </div>
        {model.data?.available ? <StatusBadge kind="success">REAL MODEL READY</StatusBadge> : <StatusBadge kind="warning">MODEL UNAVAILABLE</StatusBadge>}
      </section>

      {demoMode && (
        <div className="demo-notice">
          <StatusBadge kind="demo">DEMO MODE</StatusBadge>
          <span>Demo samples are separate. This form always calls the real trained model and never generates mock predictions.</span>
        </div>
      )}

      {model.isLoading ? (
        <LoadingState label="Checking model configuration…" />
      ) : !model.data?.available ? (
        <div className="panel unavailable-panel">
          <div className="unavailable-icon">
            <ShieldCheck size={24} />
          </div>
          <div>
            <h3>Prediction is currently unavailable</h3>
            <p>{model.data?.status_message || 'The backend model status could not be loaded.'}</p>
            <p className="muted-copy">
              Add your trained model, optional preprocessing pipeline and feature metadata to <code>backend/ml_artifacts/</code>. The backend will then expose your model's required inputs here.
            </p>
            <a className="text-link" href="/docs/model_integration_guide.md" target="_blank" rel="noreferrer">
              Read model integration guide <ArrowRight size={14} />
            </a>
          </div>
        </div>
      ) : (
        <div className="panel form-panel">
          <div className="panel-heading">
            <div>
              <h3>Transaction details</h3>
              <p>Provide the transaction amount, type, and sender balance. Transaction time is captured automatically.</p>
            </div>
            <span className="schema-count">{schema.length} model inputs</span>
          </div>

          <div className="inline-info" style={{ display: 'flex', alignItems: 'flex-start', gap: '8px' }}>
            <Info size={15} style={{ flexShrink: 0, marginTop: '2px' }} />
            <span>
              <strong>PaySim model note:</strong> In the PaySim dataset, fraud occurs in <code>TRANSFER</code> and <code>CASH_OUT</code> transactions (especially when the amount drains the sender's available balance).{' '}
              <code>PAYMENT</code>, <code>CASH_IN</code>, and <code>DEBIT</code> have 0% historical fraud in PaySim and therefore score near 0%.
            </span>
          </div>

          {error && (
            <div className="inline-error">
              <AlertTriangle size={16} />
              {error}
            </div>
          )}

          <form onSubmit={submit}>
            <div className="form-section-title" style={{ marginTop: '6px' }}>
              REQUIRED INPUTS <span>Matches trained model schema</span>
            </div>

            {schema.length ? (
              <div className="form-grid">
                {schema.map(definition => {
                  const meta = FIELD_LABELS[definition.name]
                  const labelText = meta?.label || definition.name
                  const hintText = meta?.hint || definition.description
                  const isNumeric = ['number', 'float', 'integer'].includes(definition.type || 'number')
                  return (
                    <label className="field" key={definition.name}>
                      <span>
                        {labelText} {definition.required !== false && <b>*</b>}
                      </span>
                      {definition.allowed_values?.length ? (
                        <select value={String(features[definition.name] ?? '')} onChange={e => updateFeature(definition, e.target.value)}>
                          <option value="">Select transaction type</option>
                          {definition.allowed_values.map(value => (
                            <option key={value} value={value}>
                              {TYPE_LABELS[value] || value}
                            </option>
                          ))}
                        </select>
                      ) : definition.type === 'boolean' ? (
                        <select value={String(features[definition.name] ?? '')} onChange={e => updateFeature(definition, e.target.value)}>
                          <option value="">Select value</option>
                          <option value="true">True</option>
                          <option value="false">False</option>
                        </select>
                      ) : (
                        <input
                          type={isNumeric ? 'number' : 'text'}
                          step={definition.type === 'integer' ? '1' : isNumeric ? '0.01' : undefined}
                          min={definition.name === 'amount' ? '0.01' : definition.minimum}
                          max={definition.maximum}
                          value={features[definition.name] === undefined ? '' : String(features[definition.name])}
                          onChange={e => updateFeature(definition, e.target.value)}
                          placeholder={meta?.placeholder || definition.description || `Enter ${labelText}`}
                        />
                      )}
                      {hintText && <small className="muted-copy" style={{ fontSize: '9px' }}>{hintText}</small>}
                    </label>
                  )
                })}
              </div>
            ) : (
              <p className="muted-copy">The model status endpoint did not return a feature schema.</p>
            )}

            <div className="note-line" style={{ marginTop: '14px' }}>
              <Clock size={14} />
              <span>Transaction timestamp is automatically captured by the backend when you submit.</span>
            </div>

            <div style={{ display: 'flex', flexWrap: 'wrap', alignItems: 'center', justifyContent: 'space-between', gap: '10px', marginTop: '20px' }}>
              <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px', alignItems: 'center' }}>
                <span className="muted-copy" style={{ fontSize: '10px' }}>Quick test presets:</span>
                {SAMPLE_PRESETS.map(preset => (
                  <button
                    key={preset.label}
                    type="button"
                    className="secondary-button"
                    style={{ minHeight: '30px', padding: '0 10px', fontSize: '10px' }}
                    onClick={() => applyPreset(preset.values)}
                  >
                    {preset.label}
                  </button>
                ))}
              </div>

              <div className="form-actions" style={{ marginTop: 0 }}>
                <button
                  type="button"
                  className="secondary-button"
                  onClick={() => {
                    setFeatures({})
                    setResult(null)
                    setSubmittedInput(null)
                    setError('')
                  }}
                >
                  <RotateCcw size={15} />
                  Reset
                </button>
                <button className="primary-button" type="submit" disabled={mutation.isPending || missing.length > 0}>
                  {mutation.isPending ? 'Analyzing…' : 'Analyze transaction'} <ArrowRight size={15} />
                </button>
              </div>
            </div>
          </form>
        </div>
      )}

      {mutation.isPending && <LoadingState label="Running prediction on the configured model…" />}

      {result && riskCategory && (
        <div className="panel result-panel">
          <div className="result-heading">
            <div>
              <div className="eyebrow">PREDICTION RESULT</div>
              <h3>{result.transaction_id}</h3>
            </div>
            <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap' }}>
              <StatusBadge kind={riskCategory.badge}>{riskCategory.label}</StatusBadge>
              <StatusBadge kind={result.decision === 'ALLOW' ? 'success' : 'danger'}>
                {result.decision === 'ALLOW' ? 'DECISION: ALLOW' : 'DECISION: FLAG FOR REVIEW'}
              </StatusBadge>
            </div>
          </div>

          <div className="result-score">
            <div className="score-ring" style={{ '--score': `${result.risk_score}%` } as CSSProperties}>
              <strong>{result.risk_score.toFixed(1)}%</strong>
              <span>risk score</span>
            </div>
            <div className="result-details">
              <div>
                <span>Transaction amount</span>
                <strong>{displayAmount != null ? `₹${displayAmount.toLocaleString('en-IN')}` : '—'}</strong>
              </div>
              <div>
                <span>Transaction type</span>
                <strong>{displayType || '—'}</strong>
              </div>
              <div>
                <span>Fraud probability</span>
                <strong>{(result.fraud_probability * 100).toFixed(2)}%</strong>
              </div>
              <div>
                <span>Applied threshold</span>
                <strong>{(result.threshold * 100).toFixed(0)}%</strong>
              </div>
              <div>
                <span>Final decision</span>
                <strong>{result.decision}</strong>
              </div>
              <div>
                <span>Model</span>
                <strong>
                  {result.model_name || 'Configured model'} {result.model_version ? `v${result.model_version}` : ''}
                </strong>
              </div>
              <div>
                <span>Prediction time</span>
                <strong>{new Date(result.timestamp).toLocaleString()}</strong>
              </div>
              <div>
                <span>Risk tier rule</span>
                <strong>Low &lt; {(Math.min(result.threshold * 0.5, 0.25) * 100).toFixed(0)}% · Suspicious · High ≥ {(Math.max(result.threshold, 0.7) * 100).toFixed(0)}%</strong>
              </div>
            </div>
          </div>

          <p className="disclaimer">{result.disclaimer}</p>
        </div>
      )}
    </div>
  )
}
