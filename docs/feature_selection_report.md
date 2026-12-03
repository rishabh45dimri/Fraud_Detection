# Feature Selection Report

## Overview

This report documents the feature selection process for the FraudShield AI fraud detection model and the results of the final training run with the selected configuration.

## Dataset Characteristics

- **Source**: PaySim synthetic mobile-money transaction dataset
- **Total Records**: 6,362,620
- **Fraud Cases**: 8,213 (0.129%)
- **Class Imbalance Ratio**: ~0.00129 fraud rate
- **Fraud distribution by type**: all 8,213 fraud cases occur in TRANSFER (4,097) and CASH_OUT (4,116); the other three types (PAYMENT, CASH_IN, DEBIT) contain no fraud in this dataset.

## Available Features

| Feature | Type | Description | Available at Prediction Time |
|---------|------|-------------|------------------------------|
| step | numeric | Simulated hourly time index | No - not mapped to real time |
| type | categorical | Transaction type | Yes |
| amount | numeric | Transaction amount | Yes |
| nameOrig | identifier | Sender account ID | No - unique identifier |
| oldbalanceOrg | numeric | Sender's balance before transaction | Yes - if from banking system |
| newbalanceOrig | numeric | Sender's balance after transaction | No - post-transaction data |
| nameDest | identifier | Receiver account ID | No - unique identifier |
| oldbalanceDest | numeric | Receiver's balance before transaction | Limited - rarely available |
| newbalanceDest | numeric | Receiver's balance after transaction | No - post-transaction data |
| isFraud | target | Fraud label | No - prediction target |
| isFlaggedFraud | label | Rule-based flag | No - causes leakage |

## Feature Selection Rationale

### Features Selected

1. **Transaction Amount**: The monetary value of the transaction. Fraud detection is highly dependent on amount thresholds.

2. **Transaction Type**: Different transaction types have different fraud patterns. In PaySim, fraud occurs exclusively in TRANSFER and CASH_OUT.

3. **Sender's Balance (oldbalanceOrg)**: Indicates whether the transaction is large relative to available funds.

### Features Excluded - Detailed Reasoning

1. **step** (hourly index): Cannot be reliably mapped to real-world time at prediction time. The step represents a simulated hourly counter, and without a known starting point, it cannot be used for time-based predictions.

2. **nameOrig, nameDest**: Unique account identifiers. These would create overfitting to specific accounts and are not available in a pre-authorization fraud detection system.

3. **newbalanceOrig, newbalanceDest**: Post-transaction balances. Fraud prediction must occur before the transaction completes.

4. **isFlaggedFraud**: An existing rule-based flag. Using this would create target leakage as it's derived from fraud patterns.

5. **oldbalanceDest**: While potentially predictive, the recipient's balance is rarely available at transaction authorization time in real banking systems. When it is available (e.g., in some inter-bank transfers), it could supplement the model.

## Final Selected Features

### Configuration B - Recommended Input

| Feature | User Input | System Input |
|---------|------------|--------------|
| amount | Yes (user enters) | — |
| type | Yes (dropdown) | — |
| oldbalanceOrg | Yes (simulated for educational use) | Would come from bank API |

## Why This Configuration Was Selected

The **Recommended (B) configuration** was selected because:

1. **Input complexity is minimal**: Only 3 fields required at transaction time (the project requirement)
2. **All features are practically available**: Sender balance comes from banking APIs in real deployments
3. **Genuine training results below confirm it discriminates well**: test F1 0.9138 with the RandomForest

## Model Performance Comparison (Genuine Run Output)

The final training run (`backend/train_final_model.py`, 2026-12-02) trained configuration B with two models on a sampled chronological split (see `docs/model_training_report.md` for the full methodology and sampling disclosure). Only configuration B was trained — no A/C comparison was run, so no numbers are claimed for those configurations.

Test window (steps 632–743, 8,349 rows, 1,252 fraud), at each model's validation-optimized threshold:

| Configuration | Model | Threshold | Precision | Recall | F1-Score | ROC-AUC | Avg Precision | FP | FN | Test Cost |
|---------------|-------|-----------|-----------|--------|----------|---------|---------------|-----|-----|-----------|
| B_recommended | LogisticRegression | 0.43 | 0.5243 | 1.0000 | 0.6879 | 0.9686 | 0.8588 | 1,136 | 0 | 22,720 |
| **B_recommended** | **RandomForest (SELECTED)** | **0.41** | **0.8419** | **0.9992** | **0.9138** | **0.9988** | **0.9930** | **235** | **1** | **5,700** |

Source: `reports/feature_configuration_comparison.csv` (written directly by the training script).

## Business Impact Analysis (Genuine Run Output)

At the RandomForest's optimized threshold 0.41 on the test window:

- **False Positives** (legitimate transactions flagged): 235
- **False Negatives** (fraud missed): 1

**Business Costs** (using Cost_FN=1000, Cost_FP=20):

- False Negative Cost: 1 × 1,000 = 1,000
- False Positive Cost: 235 × 20 = 4,700
- **Total Test-Window Cost**: 5,700

For comparison, LogisticRegression at its own optimum (0.43) flags 1,136 legitimate transactions (cost 22,720) — 4× the RandomForest's cost — which is why the RandomForest was selected.

## Recommendations for Production

1. In a real banking system, sender balance would come from the account ledger API
2. Consider adding behavioral features (velocity, device fingerprint) at the system level
3. Monitor model drift and retrain periodically
4. Implement human review for borderline cases
5. Re-run the cost optimizer (`POST /api/v1/threshold/optimize`) as new labelled data arrives; the trained optimum (0.41) was confirmed independently by the in-app optimizer on the exported validation probabilities
