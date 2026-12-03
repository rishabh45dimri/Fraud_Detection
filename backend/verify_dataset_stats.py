#!/usr/bin/env python3
"""One streaming pass over the raw PaySim CSV to verify dataset stats cited in docs."""
import os

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "raw" / "PS_20174392719_1491204439457_log.csv"

type_counts = {}
fraud_by_type = {}
n_rows = 0
n_fraud = 0
fraud_obo_zero = 0          # fraud rows with oldbalanceOrg == 0
cashout_fraud = 0           # CASH_OUT fraud rows
cashout_fraud_obd_zero = 0  # CASH_OUT fraud rows with oldbalanceDest == 0
transfer_fraud = 0
flagged_fraud = 0
step_min, step_max = None, None

usecols = ["step", "type", "oldbalanceOrg", "oldbalanceDest", "isFraud", "isFlaggedFraud"]

for chunk in pd.read_csv(DATA_PATH, usecols=usecols, chunksize=500_000):
    n_rows += len(chunk)
    vc = chunk["type"].value_counts()
    for t, c in vc.items():
        type_counts[t] = type_counts.get(t, 0) + int(c)
    fraud = chunk["isFraud"] == 1
    n_fraud += int(fraud.sum())
    fv = chunk.loc[fraud, "type"].value_counts()
    for t, c in fv.items():
        fraud_by_type[t] = fraud_by_type.get(t, 0) + int(c)
    fraud_obo_zero += int((chunk.loc[fraud, "oldbalanceOrg"] == 0).sum())
    co_fraud = fraud & (chunk["type"] == "CASH_OUT")
    cashout_fraud += int(co_fraud.sum())
    cashout_fraud_obd_zero += int((chunk.loc[co_fraud, "oldbalanceDest"] == 0).sum())
    transfer_fraud = fraud_by_type.get("TRANSFER", 0)
    flagged_fraud += int(chunk["isFlaggedFraud"].sum())
    s = chunk["step"]
    lo, hi = int(s.min()), int(s.max())
    step_min = lo if step_min is None else min(step_min, lo)
    step_max = hi if step_max is None else max(step_max, hi)

print(f"rows={n_rows:,} fraud={n_fraud:,} ({n_fraud / n_rows:.5%})")
print(f"step range: {step_min}-{step_max}")
print(f"isFlaggedFraud total: {flagged_fraud:,}")
print("type distribution:")
for t, c in sorted(type_counts.items(), key=lambda kv: -kv[1]):
    fr = fraud_by_type.get(t, 0)
    print(f"  {t:9s} count={c:>9,} pct={c / n_rows:6.2%} fraud={fr:>5,} fraud_rate={fr / c:.4%}")
print(f"fraud with oldbalanceOrg==0: {fraud_obo_zero:,} / {n_fraud:,} = {fraud_obo_zero / n_fraud:.3%}")
print(f"CASH_OUT fraud with oldbalanceDest==0: {cashout_fraud_obd_zero:,} / {cashout_fraud:,} = {cashout_fraud_obd_zero / cashout_fraud:.3%}")
