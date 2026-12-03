import { useState } from 'react'
import { Navigate, Route, Routes } from 'react-router-dom'
import { AppModeContext } from './context/AppModeContext'
import { PageLayout } from './components/layout/PageLayout'
import Dashboard from './pages/Dashboard'
import AnalyzeTransaction from './pages/AnalyzeTransaction'
import Transactions from './pages/Transactions'
import ModelPerformance from './pages/ModelPerformance'
import CostOptimizer from './pages/CostOptimizer'
import Settings from './pages/Settings'
import TransactionDetails from './pages/TransactionDetails'
import NotFound from './pages/NotFound'

export default function App() {
  const [demoMode, setDemoMode] = useState(false)
  return <AppModeContext.Provider value={{ demoMode, setDemoMode }}><PageLayout><Routes>
    <Route path="/" element={<Dashboard />} />
    <Route path="/analyze" element={<AnalyzeTransaction />} />
    <Route path="/transactions" element={<Transactions />} />
    <Route path="/transactions/:id" element={<TransactionDetails />} />
    <Route path="/model-performance" element={<ModelPerformance />} />
    <Route path="/cost-optimizer" element={<CostOptimizer />} />
    <Route path="/settings" element={<Settings />} />
    <Route path="/404" element={<NotFound />} />
    <Route path="*" element={<Navigate to="/404" replace />} />
  </Routes></PageLayout></AppModeContext.Provider>
}
