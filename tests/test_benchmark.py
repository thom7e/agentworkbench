import json
from pathlib import Path

import pytest

from benchmark.run_benchmark import is_correct

BENCH = Path(__file__).resolve().parent.parent / "benchmark"
TASKS = {t["id"]: t for t in json.loads((BENCH / "tasks.json").read_text(encoding="utf-8"))}


@pytest.mark.parametrize("answer, expected", [
    ("Pay at pickup to avoid fees.", True),
    ("Customers pay when they pick up the order. The owner doesn’t want to deal with fees.", True),
    ("Pay online before pickup, despite the fees.", False),
    ("Customers pay at pickup, despite the fees.", False),
    ("Customers pay online to avoid fees at pickup.", False),
])
def test_decision_scoring(answer, expected):
    assert is_correct(TASKS["decision"], answer) is expected


@pytest.mark.parametrize("name", ["results-12.json", "results-60.json"])
def test_saved_results_match_scoring(name):
    rows = json.loads((BENCH / name).read_text(encoding="utf-8"))["rows"]
    assert [r["correct"] for r in rows] == [is_correct(TASKS[r["task"]], r["answer"]) for r in rows]
