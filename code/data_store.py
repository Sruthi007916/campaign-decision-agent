from pathlib import Path
import sqlite3
import csv


class CampaignDataStore:
    DATABASES = {
        "ab_tests": "ab_tests.sqlite",
        "ads": "ads.sqlite",
        "ad_limits": "ad_limits.sqlite",
        "case_scopes": "case_scopes.sqlite",
        "delivery": "delivery_report.sqlite",
        "outcomes": "outcome_reports.sqlite",
        "secondary": "secondary_reports.sqlite",
        "video_segments": "video_segment_metrics.sqlite",
    }

    TABLES = {
        "ab_tests": "ab_tests",
        "ads": "ads",
        "ad_limits": "ad_limits",
        "case_scopes": "case_scopes",
        "delivery": "delivery_report",
        "outcomes": "outcome_reports",
        "secondary": "secondary_reports",
        "video_segments": "video_segment_metrics",
    }

    def __init__(self, dataset_dir="dataset"):
        self.dataset_dir = Path(dataset_dir)

        if not self.dataset_dir.is_dir():
            raise FileNotFoundError(
                f"Dataset directory not found: {self.dataset_dir}"
            )

    def fetch(self, database, conditions=None, params=()):
        if database not in self.DATABASES:
            raise ValueError(f"Unknown database: {database}")

        db_path = self.dataset_dir / self.DATABASES[database]
        table = self.TABLES[database]

        if not db_path.is_file():
            raise FileNotFoundError(f"Database not found: {db_path}")

        query = f'SELECT * FROM "{table}"'
        if conditions:
            query += " WHERE " + conditions

        with sqlite3.connect(db_path) as connection:
            connection.row_factory = sqlite3.Row
            rows = connection.execute(query, params).fetchall()
            return [dict(row) for row in rows]

    def load_requests(self, filename="marketing_requests.csv"):
        path = self.dataset_dir / filename

        with path.open(encoding="utf-8-sig", newline="") as file:
            return list(csv.DictReader(file))

    def load_brief(self, filename):
        path = self.dataset_dir / "campaign_briefs" / filename

        if not path.is_file():
            return None

        return path.read_text(encoding="utf-8")

    def load_case_context(self, request):
        case_id = request["case_id"]
        campaign_id = request["campaign_id"]
        cutoff = request["as_of"]

        scopes = self.fetch(
            "case_scopes",
            "case_id = ?",
            (case_id,)
        )

        scope_ids = [row["scope_id"] for row in scopes]

        if scope_ids:
            placeholders = ",".join("?" for _ in scope_ids)
            deliveries = self.fetch(
                "delivery",
                f"scope_id IN ({placeholders}) AND delivery_date <= ?",
                (*scope_ids, cutoff)
            )
        else:
            deliveries = []

        ads = self.fetch(
            "ads",
            "campaign_id = ?",
            (campaign_id,)
        )

        ad_ids = list({row["ad_id"] for row in ads})
        delivery_ids = [row["delivery_id"] for row in deliveries]

        limits = []
        if scope_ids and ad_ids:
            scope_marks = ",".join("?" for _ in scope_ids)
            ad_marks = ",".join("?" for _ in ad_ids)
            limits = self.fetch(
                "ad_limits",
                f"scope_id IN ({scope_marks}) "
                f"AND ad_id IN ({ad_marks}) "
                "AND effective_on <= ? AND reported_on <= ?",
                (*scope_ids, *ad_ids, cutoff, cutoff)
            )

        outcomes = []
        secondary = []
        ab_tests = []
        video_segments = []

        if delivery_ids:
            marks = ",".join("?" for _ in delivery_ids)

            outcomes = self.fetch(
                "outcomes",
                f"delivery_id IN ({marks}) AND reported_on <= ?",
                (*delivery_ids, cutoff)
            )

            secondary = self.fetch(
                "secondary",
                f"delivery_id IN ({marks}) AND reported_on <= ?",
                (*delivery_ids, cutoff)
            )

            ab_tests = self.fetch(
                "ab_tests",
                f"delivery_id IN ({marks}) AND reported_on <= ?",
                (*delivery_ids, cutoff)
            )

            video_segments = self.fetch(
                "video_segments",
                f"delivery_id IN ({marks}) AND reported_on <= ?",
                (*delivery_ids, cutoff)
            )

        return {
            "request": request,
            "scopes": scopes,
            "deliveries": deliveries,
            "ads": ads,
            "ad_limits": limits,
            "outcomes": outcomes,
            "secondary_reports": secondary,
            "ab_tests": ab_tests,
            "video_segments": video_segments,
            "cutoff": cutoff,
        }
