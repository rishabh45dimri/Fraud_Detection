export type Decision = 'ALLOW' | 'FLAG_FOR_REVIEW'
export interface ModelStatus {
  available: boolean; loaded: boolean; model_name: string | null; model_version: string | null;
  model_type: string | null; feature_schema: { features: FeatureDefinition[] } | null;
  prediction_mode: string; status_message: string; load_error?: string | null;
}
export interface FeatureDefinition {
  name: string; type?: string; required?: boolean; minimum?: number; maximum?: number;
  allowed_values?: string[]; description?: string;
}
export interface Transaction {
  id: string; amount: number | null; transaction_type: string | null; features?: Record<string, unknown>;
  fraud_probability: number; decision: Decision; threshold: number; model_name?: string | null;
  model_version?: string | null; prediction_mode?: string; prediction_timestamp?: string; timestamp?: string;
}
export interface TransactionPage { items: Transaction[]; total: number; page: number; per_page: number; pages: number }
export interface DashboardMetrics {
  total_transactions: number; flagged_transactions: number; predicted_allow_transactions: number;
  flagged_percentage: number; estimated_fraud_loss: number | null; estimated_fraud_loss_prevented: number | null;
  loss_metrics_note: string;
}
export interface CostMatrix { cost_fn: number; cost_fp: number; cost_tp: number; cost_tn: number }
export interface ThresholdState { threshold: number; cost_matrix: CostMatrix }
export interface PredictionResult {
  transaction_id: string; amount?: number | null; transaction_type?: string | null;
  fraud_probability: number; risk_score: number; threshold: number; decision: Decision;
  model_name: string | null; model_version: string | null; prediction_mode: string; timestamp: string; disclaimer: string;
}
