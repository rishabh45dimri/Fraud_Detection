import { useMemo } from 'react'
import { Bar, BarChart, CartesianGrid, Cell, Line, LineChart, Pie, PieChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import type { Transaction } from '../../types'
import { EmptyState } from '../common/StatePanel'

export function DashboardCharts({ rows }: { rows: Transaction[] }) {
  const data = useMemo(() => {
    const byDate = new Map<string, number>()
    const decisions = [{ name: 'Allow', value: 0, fill: '#65cfa0' }, { name: 'Flagged', value: 0, fill: '#ef7c88' }]
    const risk = [{ band: '0–25%', count: 0 }, { band: '25–50%', count: 0 }, { band: '50–75%', count: 0 }, { band: '75–100%', count: 0 }]
    const amounts = [{ band: '₹0–1k', count: 0 }, { band: '₹1k–5k', count: 0 }, { band: '₹5k–10k', count: 0 }, { band: '₹10k+', count: 0 }]
    rows.forEach(row => {
      const date = new Date(row.prediction_timestamp || row.timestamp || '')
      if (!Number.isNaN(date.getTime())) {
        const key = date.toLocaleDateString('en-IN', { day: '2-digit', month: 'short' })
        byDate.set(key, (byDate.get(key) || 0) + 1)
      }
      decisions[row.decision === 'ALLOW' ? 0 : 1].value += 1
      const score = row.fraud_probability * 100
      risk[Math.min(3, Math.floor(score / 25))].count += 1
      if (row.amount != null) {
        const index = row.amount < 1000 ? 0 : row.amount < 5000 ? 1 : row.amount < 10000 ? 2 : 3
        amounts[index].count += 1
      }
    })
    return { trend: Array.from(byDate, ([date, transactions]) => ({ date, transactions })), decisions: decisions.filter(item => item.value > 0), risk, amounts }
  }, [rows])
  if (!rows.length) return <div className="panel"><EmptyState title="Charts will appear when records exist" description="Charts are calculated from actual stored prediction records, or from the separately labelled demo samples." /></div>
  return <section className="chart-grid">
    <div className="panel dashboard-chart"><div className="panel-heading"><div><h3>Transactions over time</h3><p>Count of available records by date</p></div></div><div className="chart-box"><ResponsiveContainer width="100%" height="100%"><LineChart data={data.trend}><CartesianGrid strokeDasharray="3 3" stroke="#243247" /><XAxis dataKey="date" stroke="#8290a5" /><YAxis allowDecimals={false} stroke="#8290a5" /><Tooltip contentStyle={{ background: '#101a2a', border: '1px solid #2a3b52', borderRadius: 9 }} /><Line type="monotone" dataKey="transactions" name="Transactions" stroke="#58c9c0" strokeWidth={2} dot={{ r: 3 }} /></LineChart></ResponsiveContainer></div></div>
    <div className="panel dashboard-chart"><div className="panel-heading"><div><h3>Decision distribution</h3><p>Allow versus flagged decisions</p></div></div><div className="chart-box"><ResponsiveContainer width="100%" height="100%"><PieChart><Pie data={data.decisions} dataKey="value" nameKey="name" innerRadius={52} outerRadius={82} paddingAngle={4}>{data.decisions.map(entry => <Cell key={entry.name} fill={entry.fill} />)}</Pie><Tooltip contentStyle={{ background: '#101a2a', border: '1px solid #2a3b52', borderRadius: 9 }} /></PieChart></ResponsiveContainer></div><div className="chart-legend"><span><i className="legend-green"/>Allow</span><span><i className="legend-red"/>Flagged</span></div></div>
    <div className="panel dashboard-chart"><div className="panel-heading"><div><h3>Risk score distribution</h3><p>Risk probability grouped into bands</p></div></div><div className="chart-box"><ResponsiveContainer width="100%" height="100%"><BarChart data={data.risk}><CartesianGrid strokeDasharray="3 3" stroke="#243247" /><XAxis dataKey="band" stroke="#8290a5" /><YAxis allowDecimals={false} stroke="#8290a5" /><Tooltip contentStyle={{ background: '#101a2a', border: '1px solid #2a3b52', borderRadius: 9 }} /><Bar dataKey="count" name="Transactions" fill="#7195ed" radius={[4,4,0,0]} /></BarChart></ResponsiveContainer></div></div>
    <div className="panel dashboard-chart"><div className="panel-heading"><div><h3>Transaction amount distribution</h3><p>Only records with an amount supplied</p></div></div><div className="chart-box"><ResponsiveContainer width="100%" height="100%"><BarChart data={data.amounts}><CartesianGrid strokeDasharray="3 3" stroke="#243247" /><XAxis dataKey="band" stroke="#8290a5" /><YAxis allowDecimals={false} stroke="#8290a5" /><Tooltip contentStyle={{ background: '#101a2a', border: '1px solid #2a3b52', borderRadius: 9 }} /><Bar dataKey="count" name="Transactions" fill="#d1a56b" radius={[4,4,0,0]} /></BarChart></ResponsiveContainer></div></div>
  </section>
}
