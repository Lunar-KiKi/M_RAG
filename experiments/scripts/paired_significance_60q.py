"""질문 60개 x 8조건 결과에서 각 조건을 기준 조건(H0C0S0)과 질문 단위로 짝지어 비교한다.

- 차이 평균의 95% 신뢰구간: paired bootstrap 10,000회 (seed 42)
- 유의성: Wilcoxon signed-rank 검정, 지표마다 7개 비교에 Holm 보정
입력: FINALDOCS/DATA/FACTORIAL_OBSERVATIONS_60Q.csv
"""
from pathlib import Path
import sys

import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "FINALDOCS" / "DATA" / "FACTORIAL_OBSERVATIONS_60Q.csv"
METRICS = ["answer_relevancy", "faithfulness", "korean_ratio"]
BASE = "H0C0S0"


def holm(pvalues):
    order = np.argsort(pvalues)
    adjusted = np.empty(len(pvalues))
    running = 0.0
    for rank, index in enumerate(order):
        running = max(running, (len(pvalues) - rank) * pvalues[index])
        adjusted[index] = min(1.0, running)
    return adjusted


def main() -> None:
    frame = pd.read_csv(DATA)
    rng = np.random.default_rng(42)
    rows = []
    for metric in METRICS:
        pivot = frame.pivot(index="query_id", columns="condition", values=metric)
        found = []
        for condition in sorted(c for c in pivot.columns if c != BASE):
            pair = pivot[[BASE, condition]].dropna()
            diff = (pair[condition] - pair[BASE]).to_numpy()
            boots = rng.choice(diff, (10000, len(diff))).mean(axis=1)
            test = stats.wilcoxon(diff)
            found.append({
                "metric": metric, "condition": condition, "n": len(diff),
                "base_mean": pair[BASE].mean(), "cond_mean": pair[condition].mean(),
                "diff": diff.mean(), "ci_low": np.percentile(boots, 2.5),
                "ci_high": np.percentile(boots, 97.5), "p": test.pvalue,
                "up": int((diff > 0).sum()), "down": int((diff < 0).sum()),
            })
        for row, p_holm in zip(found, holm(np.array([r["p"] for r in found]))):
            row["p_holm"] = p_holm
            rows.append(row)
    out = pd.DataFrame(rows)
    out.to_csv(sys.stdout, index=False, float_format="%.4f")


if __name__ == "__main__":
    main()
