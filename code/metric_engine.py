from datetime import date


class MetricEngine:
    @staticmethod
    def number(value):
        if value is None or value == "":
            return None
        try:
            return float(value)
        except (TypeError, ValueError):
            return None

    @staticmethod
    def is_settled(settles_on, as_of):
        if not settles_on:
            return False
        return str(settles_on)[:10] <= str(as_of)[:10]

    def analyze(self, context):
        request = context["request"]
        as_of = request["as_of"]
        success_event = request["success_event"]
        secondary_metric = request["secondary_metric"]

        outcomes_by_delivery = {}
        for row in context["outcomes"]:
            if row.get("event") != success_event:
                continue
            delivery_id = row["delivery_id"]
            outcomes_by_delivery.setdefault(delivery_id, []).append(row)

        secondary_by_delivery = {}
        for row in context["secondary_reports"]:
            if row.get("metric") != secondary_metric:
                continue
            delivery_id = row["delivery_id"]
            secondary_by_delivery.setdefault(delivery_id, []).append(row)

        results = []

        for delivery in context["deliveries"]:
            delivery_id = delivery["delivery_id"]
            spend = self.number(delivery.get("spend_usd"))
            clicks = self.number(delivery.get("clicks"))
            impressions = self.number(delivery.get("impressions"))

            outcome_rows = outcomes_by_delivery.get(delivery_id, [])
            settled_outcomes = [
                row for row in outcome_rows
                if self.is_settled(row.get("settles_on"), as_of)
            ]

            outcome_count = sum(
                self.number(row.get("count")) or 0
                for row in settled_outcomes
            ) if settled_outcomes else None

            secondary_rows = secondary_by_delivery.get(delivery_id, [])
            settled_secondary = [
                row for row in secondary_rows
                if self.is_settled(row.get("settles_on"), as_of)
            ]

            numerator = sum(
                self.number(row.get("numerator")) or 0
                for row in settled_secondary
            ) if settled_secondary else None

            denominator = sum(
                self.number(row.get("denominator")) or 0
                for row in settled_secondary
            ) if settled_secondary else None

            secondary_rate = (
                numerator / denominator * 100
                if numerator is not None and denominator
                else None
            )

            results.append({
                "delivery_id": delivery_id,
                "ad_id": delivery.get("ad_id"),
                "scope_id": delivery.get("scope_id"),
                "spend_usd": spend,
                "impressions": impressions,
                "clicks": clicks,
                "ctr_pct": clicks / impressions * 100
                if clicks is not None and impressions else None,
                "outcome_count": outcome_count,
                "cost_per_outcome": spend / outcome_count
                if spend is not None and outcome_count else None,
                "secondary_rate_pct": secondary_rate,
                "outcome_status": "confirmed" if outcome_count is not None else "pending",
                "secondary_status": "confirmed" if secondary_rate is not None else "pending"
            })

        return results
