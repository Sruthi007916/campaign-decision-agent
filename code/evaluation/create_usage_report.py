from pathlib import Path

report = """# Usage Report

## Execution Details

- Agent type: Deterministic Python decision pipeline
- Model provider: None
- Model name: None
- External LLM calls: 0
- Input tokens: 0
- Output tokens: 0
- Estimated model API cost: $0.00

## Components

- SQLite campaign data retrieval
- Historical metric analysis
- Eligibility and budget checks
- Objective-based candidate ranking
- Creative signal analysis
- CSV output generation
- Structural evaluation

## Limitations

No external language model was called during this execution.
The current evaluation checks output structure and basic allocation safety.
It does not establish recommendation accuracy, causal campaign lift, or full compliance with every campaign-specific constraint.
"""

Path(__file__).resolve().parent.joinpath("usage_report.md").write_text(
    report, encoding="utf-8"
)

print("LLM calls recorded: 0")
print("Estimated API cost: $0.00")
print("Usage report created!")
