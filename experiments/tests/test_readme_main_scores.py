"""README 주요 결과 표의 조건별 평균을 체크인된 답변별 점수에서 다시 계산해 대조한다."""

import csv
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "FINALDOCS" / "DATA" / "FACTORIAL_OBSERVATIONS_60Q.csv"
README = ROOT / "README.md"
CONDITIONS = {
    "1 미적용": "H0C0S0",
    "2 HyDE": "H1C0S0",
    "3 CAD": "H0C1S0",
    "4 SCD": "H0C0S1",
    "5 HyDE+CAD": "H1C1S0",
    "6 HyDE+SCD": "H1C0S1",
    "7 CAD+SCD": "H0C1S1",
    "8 HyDE+CAD+SCD": "H1C1S1",
}
# README 표 열 순서: 근거 충실도, 답변 관련성, 문맥 정밀도, 문맥 재현율, 한국어 문자 비율
METRICS = [
    "faithfulness",
    "answer_relevancy",
    "context_precision",
    "context_recall",
    "korean_ratio",
]


def _means():
    values = defaultdict(list)
    with DATA.open(encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            for metric in METRICS:
                if row[metric] not in ("", "nan", "NaN"):
                    values[(row["condition"], metric)].append(float(row[metric]))
    return {key: sum(v) / len(v) for key, v in values.items()}


def _readme_rows():
    text = README.read_text(encoding="utf-8")
    rows = {}
    for label in CONDITIONS:
        match = re.search(rf"^\| {re.escape(label)} \|(.+)$", text, re.MULTILINE)
        assert match, f"README 표에 {label} 행이 없습니다"
        cells = [c.strip().strip("*") for c in match.group(1).split("|")]
        rows[label] = [float(c) for c in cells[: len(METRICS)]]
    return rows


def test_readme_table_matches_checked_in_scores():
    means = _means()
    for label, values in _readme_rows().items():
        for metric, shown in zip(METRICS, values):
            computed = means[(CONDITIONS[label], metric)]
            assert abs(computed - shown) <= 0.0005, (label, metric, computed, shown)
