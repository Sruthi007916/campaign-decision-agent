class CreativeEngine:
    def analyze(self, context):
        recommendations = []
        comparisons = []

        ads = {row["ad_id"]: row for row in context["ads"]}
        deliveries = {row["delivery_id"]: row for row in context["deliveries"]}

        segments_by_delivery = {}
        for row in context["video_segments"]:
            segments_by_delivery.setdefault(row["delivery_id"], []).append(row)

        for delivery_id, segments in segments_by_delivery.items():
            segments.sort(key=lambda x: x["segment_start_ms"])
            for segment in segments:
                start = segment.get("playbacks_at_start")
                end = segment.get("playbacks_at_end")
                clicks = segment.get("cta_clicks")

                if start is None or end is None or not start:
                    continue

                drop_rate = (float(start) - float(end)) / float(start) * 100
                click_rate = float(clicks or 0) / float(start) * 100

                if drop_rate >= 40 and click_rate < 3:
                    delivery = deliveries.get(delivery_id, {})
                    ad_id = delivery.get("ad_id")
                    if ad_id in ads:
                        recommendations.append({
                            "ad_variant_id": ad_id,
                            "element": "video_segment",
                            "proposed_change": "Test a shorter opening that communicates the main offer earlier.",
                            "reference": {
                                "start_ms": segment["segment_start_ms"],
                                "end_ms": segment["segment_end_ms"],
                                "observed_drop_rate_pct": round(drop_rate, 2)
                            }
                        })

        tests = {}
        for row in context["ab_tests"]:
            tests.setdefault(row["comparison_id"], []).append(row)

        for comparison_id, arms in tests.items():
            if len(arms) < 2:
                continue

            comparisons.append({
                "status": "analyzed",
                "comparison_id": comparison_id,
                "arms": [
                    {
                        "arm_id": arm["arm_id"],
                        "delivery_id": arm["delivery_id"]
                    }
                    for arm in arms
                ],
                "varied": arms[0].get("changed_element"),
                "held_fixed": arms[0].get("held_fixed"),
                "finding": "Experiment metadata is available. Compare settled qualifying outcomes and secondary metrics before selecting a winner."
            })

        return recommendations, comparisons
