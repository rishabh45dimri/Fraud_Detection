import { api } from './api'
import type { CostMatrix, ThresholdState } from '../types'
export const thresholdService = {
  get: async () => (await api.get<ThresholdState>('/threshold')).data,
  update: async (threshold: number) => (await api.put<ThresholdState>('/threshold', { threshold })).data,
  updateCosts: async (cost_matrix: CostMatrix) => (await api.put<ThresholdState>('/threshold/costs', cost_matrix)).data,
  uploadValidation: async (rows: { actual_label: number; fraud_probability: number }[]) => (await api.post('/threshold/validation-data', { dataset_type: 'validation', rows })).data,
  optimize: async (cost_matrix: CostMatrix, current_threshold: number) => (await api.post('/threshold/optimize', { cost_matrix, current_threshold, step: 0.01 })).data,
}
