class DecisionEngine:
    def number(self, value):
        try:
            return None if value is None or value == "" else float(value)
        except (TypeError, ValueError):
            return None

    def eligible(self, value):
        return str(value).strip().lower() in ("1", "true", "yes", "eligible")

    def within_secondary_limit(self, rate, request):
        if rate is None:
            return False

        limit = self.number(request.get("secondary_limit_pct"))
        if limit is None:
            return True

        operator = str(request.get("secondary_operator") or "<=").strip()

        if operator in ("<", "<="):
            return rate <= limit if operator == "<=" else rate < limit
        if operator in (">", ">="):
            return rate >= limit if operator == ">=" else rate > limit
        if operator in ("=", "=="):
            return rate == limit

        return False

    def rank_candidates(self, context, metrics):
        request = context["request"]
        budget = self.number(request.get("budget_usd")) or 0
        scopes = {row["scope_id"]: row for row in context["scopes"]}
        ads = {row["ad_id"]: row for row in context["ads"]}

        limits = {}
        for row in context["ad_limits"]:
            key = (row.get("scope_id"), row.get("ad_id"))
            limits.setdefault(key, []).append(row)

        candidates = []

        for metric in metrics:
            scope = scopes.get(metric.get("scope_id"))
            ad = ads.get(metric.get("ad_id"))

            if not scope or not ad:
                continue
            if not self.eligible(scope.get("eligible")):
                continue
            if ad.get("campaign_id") != request.get("campaign_id"):
                continue
            if metric.get("outcome_status") != "confirmed":
                continue

            secondary_ok = self.within_secondary_limit(
                metric.get("secondary_rate_pct"), request
            )

            matching_limits = limits.get(
                (metric.get("scope_id"), metric.get("ad_id")), []
            )

            if matching_limits:
                active_limits = [
                    item for item in matching_limits
                    if str(item.get("effective_on") or "")[:10] <= str(request["as_of"])[:10]
                    and str(item.get("reported_on") or "")[:10] <= str(request["as_of"])[:10]
                ]
                if not active_limits:
                    continue
                latest = sorted(
                    active_limits,
                    key=lambda item: (
                        str(item.get("effective_on") or ""),
                        str(item.get("reported_on") or "")
                    )
                )[-1]
                remaining = self.number(latest.get("remaining_capacity"))
                max_spend = self.number(latest.get("max_spend_usd"))
                if remaining is not None and remaining <= 0:
                    continue
            else:
                remaining = None
                max_spend = None

            scope_cap = self.number(scope.get("max_spend_usd"))
            capacity_values = [
                value for value in (remaining, max_spend, scope_cap, budget)
                if value is not None
            ]
            capacity = min(capacity_values) if capacity_values else 0

            if capacity <= 0:
                continue

            outcomes = metric.get("outcome_count")
            spend = metric.get("spend_usd")
            cpo = metric.get("cost_per_outcome")
            objective = str(request.get("objective") or "").lower()

            if objective == "net_value":
                value = self.number(request.get("outcome_value_usd")) or 0
                incentive = self.number(request.get("incentive_cost_usd")) or 0
                score = outcomes * (value - incentive) - (spend or 0)
            elif "cost" in objective or "cpa" in objective:
                score = -(cpo if cpo is not None else float("inf"))
            else:
                score = outcomes

            candidates.append({
                "ad_id": metric["ad_id"],
                "scope_id": metric["scope_id"],
                "delivery_id": metric["delivery_id"],
                "score": score,
                "capacity_usd": capacity,
                "outcome_count": outcomes,
                "cost_per_outcome": cpo,
                "secondary_rate_pct": metric.get("secondary_rate_pct"),
                "secondary_ok": secondary_ok,
                "decision_ready": secondary_ok,
                "evidence_status": "confirmed"
            })

        candidates.sort(
            key=lambda item: (
                item["decision_ready"],
                item["score"]
            ),
            reverse=True
        )

        return candidates
