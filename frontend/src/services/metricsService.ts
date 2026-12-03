import { api } from './api'
import type { DashboardMetrics } from '../types'
export const metricsService = {
  dashboard: async () => (await api.get<DashboardMetrics>('/dashboard/metrics')).data,
  demo: async () => (await api.get<DashboardMetrics>('/demo/overview')).data,
}
