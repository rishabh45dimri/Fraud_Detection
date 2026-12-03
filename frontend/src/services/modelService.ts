import { api } from './api'
import type { ModelStatus, PredictionResult } from '../types'

export const modelService = {
  status: async () => (await api.get<ModelStatus>('/model/status')).data,
  metrics: async () => (await api.get<{ available: boolean; message: string; metrics: Record<string, unknown> | null }>('/model/metrics')).data,
  predict: async (payload: { features: Record<string, unknown>; amount?: number; transaction_type?: string }) => (await api.post<PredictionResult>('/predict', payload)).data,
}
