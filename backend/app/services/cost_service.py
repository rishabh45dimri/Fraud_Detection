from app.schemas.threshold import CostMatrix


def calculate_confusion(rows: list[tuple[int, float]], threshold: float) -> dict:
    tp = tn = fp = fn = 0
    for actual, probability in rows:
        predicted_fraud = probability >= threshold
        if actual == 1 and predicted_fraud:
            tp += 1
        elif actual == 0 and not predicted_fraud:
            tn += 1
        elif actual == 0 and predicted_fraud:
            fp += 1
        else:
            fn += 1
    precision = tp / (tp + fp) if tp + fp else None
    recall = tp / (tp + fn) if tp + fn else None
    f1 = (2 * precision * recall / (precision + recall)) if precision is not None and recall is not None and precision + recall else None
    return {"tp": tp, "tn": tn, "fp": fp, "fn": fn, "precision": precision, "recall": recall, "f1": f1,
            "flagged": tp + fp, "missed_fraud": fn, "genuine_flagged": fp}


def calculate_cost(confusion: dict, costs: CostMatrix) -> float:
    return (costs.cost_fn * confusion["fn"] + costs.cost_fp * confusion["fp"] +
            costs.cost_tp * confusion["tp"] + costs.cost_tn * confusion["tn"])
