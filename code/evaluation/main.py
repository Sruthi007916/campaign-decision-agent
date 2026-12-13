from pathlib import Path
import csv
import json

BASE = Path(__file__).resolve().parents[2]
OUTPUT = BASE / "output.csv"
REPORT = Path(__file__).resolve().parent / "evaluation.md"

EXPECTED = [
    "case_id",
    "allocations_json",
    "decision_metrics_json",
    "creative_recommendations_json",
    "comparisons_json",
    "evidence_refs_json"
]

with OUTPUT.open(encoding="utf-8", newline="") as f:
    reader = csv.DictReader(f)
    rows = list(reader)
    columns = reader.fieldnames

checks = []
checks.append(("CSV schema", columns == EXPECTED))
checks.append(("500 scored rows", len(rows) == 500))
checks.append(("Unique case IDs", len({r["case_id"] for r in rows}) == len(rows)))

json_valid = True
array_valid = True
for row in rows:
    for column in EXPECTED[1:]:
        try:
            value = json.loads(row[column])
            if not isinstance(value, list):
                array_valid = False
        except (ValueError, TypeError):
            json_valid = False

checks.append(("JSON validity", json_valid))
checks.append(("JSON array schema", array_valid))

budget_valid = True
for row in rows:
    try:
        allocations = json.loads(row["allocations_json"])
        if any(float(a["allocation_usd"]) < 0 for a in allocations):
            budget_valid = False
    except (ValueError, TypeError, KeyError):
        budget_valid = False

checks.append(("Non-negative allocations", budget_valid))

passed = sum(result for _, result in checks)

lines = [
    "# Evaluation Report",
    "",
    f"- Cases evaluated: {len(rows)}",
    f"- Checks passed: {passed}/{len(checks)}",
    "",
    "| Check | Result |",
    "|---|---|"
]

for name, result in checks:
    lines.append(f"| {name} | {'PASS' if result else 'FAIL'} |")

lines.extend([
    "",
    "This report validates output structure and basic allocation safety.",
    "It does not establish campaign-level recommendation accuracy or causal lift."
])

REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")

print("Cases evaluated:", len(rows))
print("Checks passed:", passed, "/", len(checks))
print("Evaluation report created!")
