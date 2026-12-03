import { api } from './api'
import type { TransactionPage, Transaction } from '../types'

export const transactionService = {
  list: async (params: Record<string, unknown> = {}) => (await api.get<TransactionPage>('/transactions', { params })).data,
  get: async (id: string) => (await api.get<Transaction>(`/transactions/${id}`)).data,
  remove: async (id: string) => (await api.delete(`/transactions/${id}`)).data,
  exportUrl: () => `${api.defaults.baseURL}/transactions/export.csv`,
  demo: async () => (await api.get<{ items: Transaction[]; notice: string }>('/demo/transactions')).data,
}
