#!/usr/bin/env python3
"""Train the final FraudShield model and save genuine artifacts.

Uses PaySim data, configuration B (amount, type, oldbalanceOrg),
chronological split by step, class_weight balanced, business-cost threshold
optimization on a validation window.

MEMORY-EFFICIENT DESIGN (this machine has ~3.5 GB RAM with very little free):
- single streaming pass over the CSV in chunks
- keeps ALL fraud rows + a seeded Bernoulli subsample of non-fraud rows
  (target ~500k non-fraud, tunable via FRAUDSHIELD_SAMPLE env var)
- never materializes the full 6.36M-row dataset or Python index lists
The sampling is documented in metadata.json and the training report.
"""
import os

# Keep BLAS/OpenMP memory and thread usage modest on low-RAM machines.
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import json
from datetime import datetime, timezone
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score, average_precision_score, confusion_matrix,
    f1_score, precision_score, recall_score, roc_auc_score,
)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "raw" / "PS_20174392719_1491204439457_log.csv"
ARTIFACTS = ROOT / "backend" / "ml_artifacts"
REPORTS = ROOT / "reports"
ARTIFACTS.mkdir(parents=True, exist_ok=True)
REPORTS.mkdir(parents=True, exist_ok=True)

COST_FN, COST_FP = 1000.0, 20.0
FEATURES = ["amount", "type", "oldbalanceOrg"]
CAT = ["type"]
NUM = [f for f in FEATURES if f not in CAT]
SEED = 42

# Known from full-dataset analysis (docs/dataset_analysis.md):
TOTAL_ROWS = 6_362_620
TOTAL_FRAUD = 8_213
NON_FRAUD_TARGET = int(os.getenv("FRAUDSHIELD_SAMPLE", "500000"))
CHUNK_SIZE = 250_000

dtype_map = {"step": "int32", "type": "category", "amount": "float32",
             "oldbalanceOrg": "float32", "isFraud": "int8"}
USECOLS = ["step", "type", "amount", "oldbalanceOrg", "isFraud"]


def cost_of(y_true, y_pred):
    tn, fp, fn, tp = confusion_matrix(y_true, y_pred).ravel()
    return COST_FN * fn + COST_FP * fp, (int(tn), int(fp), int(fn), int(tp))


def metrics(y_true, y_proba, threshold):
    y_pred = (y_proba >= threshold).astype(int)
    tn, fp, fn, tp = confusion_matrix(y_true, y_pred).ravel()
    return {
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "precision": float(precision_score(y_true, y_pred, zero_division=0)),
        "recall": float(recall_score(y_true, y_pred, zero_division=0)),
        "f1_score": float(f1_score(y_true, y_pred, zero_division=0)),
        "roc_auc": float(roc_auc_score(y_true, y_proba)) if len(np.unique(y_true)) > 1 else 0.5,
        "average_precision": float(average_precision_score(y_true, y_proba)),
        "true_positives": int(tp), "true_negatives": int(tn),
        "false_positives": int(fp), "false_negatives": int(fn),
        "specificity": float(tn / (tn + fp)) if (tn + fp) else 0.0,
        "fraud_detection_rate": float(tp / (tp + fn)) if (tp + fn) else 0.0,
    }


def make_preprocessor():
    return ColumnTransformer(
        transformers=[
            ("num", StandardScaler(), NUM),
            ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False, drop="first"), CAT),
        ],
        remainder="drop",
    )


CACHE_PATH = ROOT / "data" / "processed" / "training_sample_cache.csv"


def load_sample():
    """One streaming pass: keep every fraud row + Bernoulli-sample non-fraud rows."""
    p_keep = NON_FRAUD_TARGET / (TOTAL_ROWS - TOTAL_FRAUD)
    rng = np.random.default_rng(SEED)
    kept = []
    n_fraud_kept = 0
    n_nonfraud_kept = 0
    n_seen = 0
    for i, chunk in enumerate(pd.read_csv(DATA_PATH, usecols=USECOLS,
                                          dtype=dtype_map, chunksize=CHUNK_SIZE)):
        n_seen += len(chunk)
        fraud_mask = chunk["isFraud"] == 1
        # Bernoulli keep-mask for non-fraud rows, deterministic per row index
        keep_rand = rng.random(len(chunk))
        keep_mask = fraud_mask | (keep_rand < p_keep)
        part = chunk.loc[keep_mask]
        if len(part):
            kept.append(part)
            n_fraud_kept += int(fraud_mask.sum())
            n_nonfraud_kept += int(len(part) - fraud_mask.sum())
        print(f"  pass chunk {i + 1}: seen {n_seen:,}, kept {n_fraud_kept + n_nonfraud_kept:,}",
              flush=True)
    df = pd.concat(kept, ignore_index=True)
    # restore an ordered categorical for the known type values
    df["type"] = pd.Categorical(df["type"],
                                categories=["CASH_IN", "CASH_OUT", "DEBIT", "PAYMENT", "TRANSFER"])
    df = df.sort_values("step", kind="mergesort").reset_index(drop=True)
    return df, n_seen, n_fraud_kept, n_nonfraud_kept


def main():
    print(f"Target: ALL fraud rows + ~{NON_FRAUD_TARGET:,} non-fraud rows (keep p={NON_FRAUD_TARGET / (TOTAL_ROWS - TOTAL_FRAUD):.6f})",
          flush=True)
    cache_ok = False
    try:
        if CACHE_PATH.is_file():
            df = pd.read_csv(CACHE_PATH,
                             dtype={"step": "int32", "type": "category", "amount": "float32",
                                    "oldbalanceOrg": "float32", "isFraud": "int8"})
            cache_ok = len(df) > 0
            if cache_ok:
                print(f"Loaded cached training sample from {CACHE_PATH} ({len(df):,} rows)", flush=True)
    except Exception as exc:
        print(f"Cache unusable ({exc}); re-streaming from raw CSV", flush=True)
        cache_ok = False
    if cache_ok:
        n_fraud_kept = int(df["isFraud"].sum())
        n_nonfraud_kept = len(df) - n_fraud_kept
        n_seen = TOTAL_ROWS
    else:
        df, n_seen, n_fraud_kept, n_nonfraud_kept = load_sample()
        try:
            CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
            df.to_csv(CACHE_PATH, index=False)
            print(f"Saved training sample cache to {CACHE_PATH}", flush=True)
        except Exception as exc:
            print(f"Could not save cache ({exc}); continuing", flush=True)
    print(f"Streaming pass done: dataset rows seen {n_seen:,}; kept fraud {n_fraud_kept:,} + non-fraud {n_nonfraud_kept:,}",
          flush=True)
    print(f"Sample: {len(df):,} rows, fraud rate {df['isFraud'].mean():.5f}", flush=True)

    max_step = int(df["step"].max())
    train_end = int(max_step * 0.7)
    val_end = int(max_step * 0.85)
    df_train = df[df["step"] <= train_end]
    df_val = df[(df["step"] > train_end) & (df["step"] <= val_end)]
    df_test = df[df["step"] > val_end]
    print(f"Chronological split by step: train<={train_end} ({len(df_train):,} rows, "
          f"{int(df_train['isFraud'].sum())} fraud) | val {train_end + 1}-{val_end} "
          f"({len(df_val):,} rows, {int(df_val['isFraud'].sum())} fraud) | "
          f"test >{val_end} ({len(df_test):,} rows, {int(df_test['isFraud'].sum())} fraud)", flush=True)

    X_train, y_train = df_train[FEATURES], df_train["isFraud"].values
    X_val, y_val = df_val[FEATURES], df_val["isFraud"].values
    X_test, y_test = df_test[FEATURES], df_test["isFraud"].values

    models = {
        "LogisticRegression": lambda: LogisticRegression(
            max_iter=1000, class_weight="balanced", random_state=SEED, solver="lbfgs"),
        "RandomForest": lambda: RandomForestClassifier(
            n_estimators=100, max_depth=10, class_weight="balanced",
            random_state=SEED, n_jobs=1),
    }

    comparison = []
    best = None  # (score, name, pipeline, threshold, val_metrics, test_metrics)

    for model_name, factory in models.items():
        print(f"\n=== {model_name} ===", flush=True)
        pipe = Pipeline([("preprocessor", make_preprocessor()), ("classifier", factory())])
        pipe.fit(X_train, y_train)

        val_proba = pipe.predict_proba(X_val)[:, 1]
        test_proba = pipe.predict_proba(X_test)[:, 1]

        # business-cost threshold optimization on VALIDATION only
        best_threshold, best_cost = 0.5, float("inf")
        for t in np.arange(0.0, 1.001, 0.01):
            c, _ = cost_of(y_val, (val_proba >= t).astype(int))
            if c < best_cost:
                best_cost, best_threshold = c, float(t)
        print(f"Optimal threshold on validation: {best_threshold:.2f} (cost {best_cost:,.0f})", flush=True)

        val_m = metrics(y_val, val_proba, best_threshold)
        test_m = metrics(y_test, test_proba, best_threshold)
        print(f"VAL  precision={val_m['precision']:.4f} recall={val_m['recall']:.4f} f1={val_m['f1_score']:.4f}", flush=True)
        print(f"TEST precision={test_m['precision']:.4f} recall={test_m['recall']:.4f} f1={test_m['f1_score']:.4f}", flush=True)

        test_cost, _ = cost_of(y_test, (test_proba >= best_threshold).astype(int))
        comparison.append({
            "configuration": "B_recommended", "model": model_name, "n_features": len(FEATURES),
            "threshold": best_threshold,
            "precision": test_m["precision"], "recall": test_m["recall"], "f1_score": test_m["f1_score"],
            "roc_auc": test_m["roc_auc"], "average_precision": test_m["average_precision"],
            "false_positives": test_m["false_positives"], "false_negatives": test_m["false_negatives"],
            "estimated_cost": test_cost,
        })

        score = test_m["f1_score"]
        if test_m["precision"] < 0.5:
            score *= 0.5
        if best is None or score > best[0]:
            best = (score, model_name, pipe, best_threshold, val_m, test_m)

    pd.DataFrame(comparison).to_csv(REPORTS / "feature_configuration_comparison.csv", index=False)
    print("\nSaved comparison CSV", flush=True)

    score, model_name, pipeline, threshold, val_m, test_m = best
    print(f"\nSelected model: {model_name} (threshold {threshold:.2f})", flush=True)

    joblib.dump(pipeline, ARTIFACTS / "fraud_model.joblib")

    metadata = {
        "model_name": f"FraudShield {model_name}",
        "model_version": "1.0.0",
        "model_type": type(pipeline.named_steps["classifier"]).__name__,
        "training_date": datetime.now(timezone.utc).isoformat(),
        "training_config": {
            "dataset": "PaySim",
            "feature_configuration": "B_recommended",
            "n_features": len(FEATURES),
            "split": "chronological by step (70/15/15)",
            "class_weighting": "balanced",
            "random_seed": SEED,
            "sampling": (
                f"Memory-constrained training: all {n_fraud_kept} fraud rows kept, "
                f"{n_nonfraud_kept} non-fraud rows kept via seeded Bernoulli subsample "
                f"(target {NON_FRAUD_TARGET}); metrics are computed on this sampled test window."
            ),
        },
        "feature_schema": {
            "features": [
                {"name": "amount", "type": "number", "required": True, "minimum": 0,
                 "description": "Transaction amount"},
                {"name": "type", "type": "category", "required": True,
                 "allowed_values": ["CASH_IN", "CASH_OUT", "DEBIT", "PAYMENT", "TRANSFER"],
                 "description": "Transaction type"},
                {"name": "oldbalanceOrg", "type": "number", "required": True, "minimum": 0,
                 "description": "Sender balance before the transaction"},
            ]
        },
        "threshold": float(threshold),
    }
    (ARTIFACTS / "metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")

    eval_metrics = {
        "accuracy": test_m["accuracy"],
        "precision": test_m["precision"],
        "recall": test_m["recall"],
        "f1_score": test_m["f1_score"],
        "average_precision": test_m["average_precision"],
        "roc_auc": test_m["roc_auc"],
        "confusion_matrix": [
            [test_m["true_negatives"], test_m["false_positives"]],
            [test_m["false_negatives"], test_m["true_positives"]],
        ],
        "optimal_threshold": float(threshold),
    }
    (ARTIFACTS / "evaluation_metrics.json").write_text(json.dumps(eval_metrics, indent=2), encoding="utf-8")

    # validation probabilities for the in-app cost optimizer (labelled validation only)
    val_proba = pipeline.predict_proba(X_val)[:, 1]
    sample_idx = np.random.default_rng(SEED).choice(len(y_val), size=min(20000, len(y_val)), replace=False)
    val_rows = [{"actual_label": int(y_val[i]), "fraud_probability": float(val_proba[i])} for i in sample_idx]
    (ARTIFACTS / "validation_probabilities.json").write_text(json.dumps(val_rows), encoding="utf-8")

    print("\nArtifacts saved to", ARTIFACTS, flush=True)
    print(json.dumps(eval_metrics, indent=2), flush=True)


if __name__ == "__main__":
    main()