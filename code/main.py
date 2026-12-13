
import csv
import json
from pathlib import Path

from data_store import CampaignDataStore
from metric_engine import MetricEngine
from decision_engine import DecisionEngine
from creative_engine import CreativeEngine


ROOT = Path(__file__).resolve().parent.parent
DATASET = ROOT / "dataset"
OUTPUT = ROOT / "output.csv"


def compact_json(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def check_secondary_limit(value, operator, limit):
    if value is None or limit is None:
        return None

    try:
        value = float(value)
        limit = float(limit)
    except (TypeError, ValueError):
        return None

    checks = {
        "<=": value <= limit,
        "<": value < limit,
        ">=": value >= limit,
        ">": value > limit,
        "==": value == limit
    }

    return checks.get(operator)


def allocate_budget(candidates, budget):
    remaining_budget = max(0.0, float(budget or 0))
    allocations = []
    used = set()

    for candidate in candidates:
        if not candidate.get("decision_ready"):
            continue

        key = (candidate.get("ad_id"), candidate.get("scope_id"))

        if key in used:
            continue

        used.add(key)

        capacity = max(
            0.0,
            float(candidate.get("capacity_usd") or 0)
        )

        amount = min(remaining_budget, capacity)

        if amount <= 0:
            continue

        allocations.append({
            "ad_variant_id": candidate["ad_id"],
            "scope": {"scope_id": candidate["scope_id"]},
            "allocation_usd": round(amount, 2)
        })

        remaining_budget = round(remaining_budget - amount, 2)

        if remaining_budget <= 0:
            break

    return allocations


def build_rationale(request, allocations, metrics, unallocated):
    if allocations:
        return (
            "Budget allocated only to candidates marked decision-ready "
            "by the evidence-based decision engine. "
            f"Remaining unallocated budget: ${unallocated:.2f}."
        )

    return (
        "No budget was allocated because no candidate was marked "
        "decision-ready using the available evidence at the as_of cutoff. "
        "The plan can be reconsidered when qualifying outcome and "
        "secondary metric reports settle with usable measurement "
        "denominators, allowing the primary objective and secondary "
        "limit to be verified. "
        f"Unallocated budget: ${unallocated:.2f}."
    )


def main():
    store = CampaignDataStore(DATASET)
    metric_engine = MetricEngine()
    decision_engine = DecisionEngine()
    creative_engine = CreativeEngine()

    requests = store.load_requests()
    output_rows = []

    for request in requests:
        context = store.load_case_context(request)

        metrics = metric_engine.analyze(context)

        candidates = decision_engine.rank_candidates(
            context,
            metrics
        )

        recommendations, comparisons = creative_engine.analyze(
            context
        )

        budget = float(request.get("budget_usd") or 0)

        allocations = allocate_budget(candidates, budget)

        allocated_total = sum(
            item["allocation_usd"] for item in allocations
        )

        unallocated_budget = round(
            max(0.0, budget - allocated_total),
            2
        )

        decision_metrics = []

        for metric in metrics:
            secondary_value = metric.get("secondary_rate_pct")

            meets_limit = check_secondary_limit(
                secondary_value,
                request.get("secondary_operator"),
                request.get("secondary_limit_pct")
            )

            decision_metrics.append({
                "ad_variant_id": metric["ad_id"],
                "scope": {
                    "scope_id": metric["scope_id"]
                },
                "primary": {
                    "name": request["success_event"],
                    "value": metric["outcome_count"],
                    "unit": "count",
                    "status": metric["outcome_status"]
                },
                "secondary": {
                    "name": request["secondary_metric"],
                    "value": secondary_value,
                    "unit": "percent",
                    "status": metric["secondary_status"],
                    "operator": request.get("secondary_operator"),
                    "limit": request.get("secondary_limit_pct"),
                    "meets_limit": meets_limit
                }
            })

        evidence_refs = []

        for metric in metrics:
            if metric.get("delivery_id"):
                evidence_refs.append({
                    "source_id": metric["delivery_id"],
                    "detail": (
                        "Historical delivery and performance evidence"
                    )
                })

        rationale = build_rationale(
            request,
            allocations,
            metrics,
            unallocated_budget
        )

        output_rows.append({
            "case_id": request["case_id"],
            "allocations_json": compact_json(allocations),
            "unallocated_budget_usd": unallocated_budget,
            "decision_metrics_json": compact_json(decision_metrics),
            "creative_recommendations_json": compact_json(
                recommendations
            ),
            "comparisons_json": compact_json(comparisons),
            "evidence_refs_json": compact_json(evidence_refs),
            "rationale": rationale
        })

    columns = [
        "case_id",
        "allocations_json",
        "unallocated_budget_usd",
        "decision_metrics_json",
        "creative_recommendations_json",
        "comparisons_json",
        "evidence_refs_json",
        "rationale"
    ]

    with OUTPUT.open(
        "w",
        newline="",
        encoding="utf-8"
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=columns
        )

        writer.writeheader()
        writer.writerows(output_rows)

    print(f"Requests processed: {len(requests)}")
    print(f"Output rows created: {len(output_rows)}")
    print(f"Output columns: {len(columns)}")
    print(f"Output file: {OUTPUT}")
    print("Campaign agent completed!")


if __name__ == "__main__":
    main()

