# PaySim Dataset Analysis Report

## Overview

This document provides a comprehensive analysis of the PaySim synthetic mobile-money transaction dataset used for training the FraudShield AI fraud detection model.

## Dataset Characteristics

| Property | Value |
|----------|-------|
| **Source** | PaySim synthetic mobile-money dataset (Kaggle) |
| **Total Records** | 6,362,620 transactions |
| **Fraud Cases** | 8,213 (0.129%) |
| **Non-Fraud Cases** | 6,354,407 (99.871%) |
| **Class Imbalance Ratio** | ~1:774 |
| **Time Span** | 743 simulated hours (~31 days) |
| **Features** | 11 original columns |

## Transaction Type Distribution

| Transaction Type | Count | Percentage | Fraud Count | Fraud Rate |
|------------------|-------|------------|-------------|------------|
| CASH_OUT | 2,237,500 | 35.2% | 4,116 | 0.184% |
| PAYMENT | 2,151,495 | 33.8% | 0 | 0.000% |
| CASH_IN | 1,399,284 | 22.0% | 0 | 0.000% |
| TRANSFER | 532,909 | 8.4% | 4,097 | 0.769% |
| DEBIT | 41,432 | 0.7% | 0 | 0.000% |

### Key Finding: Fraud Only Occurs in TRANSFER and CASH_OUT
- **TRANSFER**: 4,097 fraud cases (0.769% fraud rate)
- **CASH_OUT**: 4,116 fraud cases (0.184% fraud rate)
- **PAYMENT, CASH_IN, DEBIT**: Zero fraud cases

This is a critical insight that drives feature selection - the `type` feature alone provides strong discriminative power.

## Feature Analysis

### Original Features

| Feature | Type | Description | Available at Prediction Time | Notes |
|---------|------|-------------|------------------------------|-------|
| step | numeric | Simulated hourly time index | No | Cannot map to real time |
| type | categorical | Transaction type (CASH_IN, CASH_OUT, PAYMENT, DEBIT, TRANSFER) | Yes | Strong predictor |
| amount | numeric | Transaction amount | Yes | Core feature |
| nameOrig | identifier | Sender account ID | No | Unique ID - causes overfitting |
| oldbalanceOrg | numeric | Sender's balance before transaction | Yes* | Available from banking API |
| newbalanceOrig | numeric | Sender's balance after transaction | No | Post-transaction data |
| nameDest | identifier | Receiver account ID | No | Unique ID - causes overfitting |
| oldbalanceDest | numeric | Receiver's balance before transaction | Limited | Rarely available |
| newbalanceDest | numeric | Receiver's balance after transaction | No | Post-transaction data |
| isFraud | target | Fraud label (0/1) | No | Target variable |
| isFlaggedFraud | label | Rule-based fraud flag | No | Target leakage risk |

### Candidate Derived Features (NOT used in the final model)

These transformations were considered during feature design but the final model uses only the 3 raw features (amount, type, oldbalanceOrg) with StandardScaler / OneHotEncoder preprocessing inside its Pipeline — no derived columns were computed at training or prediction time:

| Feature | Formula | Status |
|---------|---------|--------|
| balance_ratio | amount / oldbalanceOrg (if oldbalanceOrg > 0) | Not used |
| log_amount | log1p(amount) | Not used |
| hour | step % 24 | Not used (step itself excluded) |
| is_weekend_step | ((step // 24) % 7 >= 5) | Not used (step itself excluded) |

## Class Imbalance Analysis

The dataset has extreme class imbalance (0.129% fraud rate). Strategies considered:

1. **Class weighting** (selected): Using `class_weight="balanced"` in both LogisticRegression and RandomForest
2. **SMOTE**: Not used on validation/test sets to avoid data leakage
3. **Threshold optimization**: Using business cost matrix (Cost_FN=1000, Cost_FP=20)
4. **Stratified sampling**: Not used - chronological split takes precedence

## Temporal Leakage Prevention

Critical design decision: **Chronological split by `step` field**
- Train: steps 1-520 (70%)
- Validation: steps 521-631 (15%)
- Test: steps 632-743 (15%)

This prevents temporal leakage where future information could leak into training. Random splitting would artificially inflate performance metrics.

## Balance Feature Availability Analysis

### Sender Balance (oldbalanceOrg)
- **Available**: Yes, from banking system at transaction authorization time
- **Fraud pattern**: Fraudulent transactions often involve large amounts relative to sender balance (the classic PaySim "clean-out" pattern where amount equals the full balance)
- **Missing/Zero**: 0.499% of fraud cases have oldbalanceOrg = 0 (41 of 8,213 — verified by a full streaming pass on 2026-12-02, script: `backend/verify_dataset_stats.py`)

### Receiver Balance (oldbalanceDest)
- **Available**: Limited - rarely available in real-time authorization
- **Only available**: For inter-bank transfers with shared systems
- **Fraud pattern**: 30.588% of CASH_OUT frauds have oldbalanceDest = 0 (1,259 of 4,116 — verified in the same pass)

### Post-Transaction Balances (newbalanceOrig, newbalanceDest)
- **Available**: No - these are post-transaction state
- **Usage**: Cannot be used for pre-authorization fraud detection

## Data Quality Issues

1. **High class imbalance**: Requires careful evaluation metric selection (PR-AUC over ROC-AUC)
2. **Fraud only in 2 types**: Model can learn simple rules, must avoid overfitting
3. **Zero-balance accounts**: Some accounts have 0 balance but process transactions
4. **No temporal mapping**: `step` is synthetic hourly index, not real timestamp

## Recommendations

1. **Primary features**: amount, type, oldbalanceOrg (3 features - minimal viable; used by the final model)
2. **Enhanced features**: log_amount and balance_ratio are candidates for a future retrain if more inputs become acceptable
3. **Production considerations**: 
   - oldbalanceOrg comes from banking API in real deployment
   - Transaction type is known at authorization
   - Amount is always provided by user/merchant

---

*All percentages in this document were verified against the raw CSV by a full streaming pass (`backend/verify_dataset_stats.py`, kept in the repo so the figures can be re-checked anytime; run 2026-12-02): 6,362,620 rows, 8,213 fraud (0.12908%), steps 1–743, isFlaggedFraud total 16.*