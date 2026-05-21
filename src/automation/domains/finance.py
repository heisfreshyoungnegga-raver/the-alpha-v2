import csv
import io
import time
from pathlib import Path
from typing import Any

from src.automation.browser import BrowserController
from src.automation.safety import SafetyChecker


class FinanceController:
    def __init__(self, config: Any, vault: Any) -> None:
        self._config = config
        self._vault = vault
        self._browser = BrowserController(
            headless=True,
            default_timeout_ms=15000,
            stealth=True,
        )
        self._safety = SafetyChecker()
        self._data_dir = Path("~/.alpha/finance").expanduser().resolve()
        self._data_dir.mkdir(parents=True, exist_ok=True)

    async def summarize_transactions(
        self, source: str = "csv", context: str = ""
    ) -> dict[str, Any]:
        data = await self._load_transactions(source, context)
        if not data:
            return {"success": False, "error": "No transaction data available"}

        total = sum(t.get("amount", 0) for t in data)
        count = len(data)
        categories: dict[str, float] = {}
        for t in data:
            cat = t.get("category", "uncategorized")
            categories[cat] = categories.get(cat, 0) + t.get("amount", 0)

        top_categories = sorted(categories.items(), key=lambda x: -x[1])[:5]
        recent = sorted(data, key=lambda x: x.get("date", ""), reverse=True)[:10]

        return {
            "success": True,
            "summary": {
                "total_transactions": count,
                "total_amount": round(total, 2),
                "average_amount": round(total / max(count, 1), 2),
                "category_count": len(categories),
            },
            "top_categories": [{"category": c, "amount": round(a, 2)} for c, a in top_categories],
            "recent_transactions": [
                {
                    "date": t.get("date", ""),
                    "description": t.get("description", ""),
                    "amount": t.get("amount", 0),
                    "category": t.get("category", ""),
                }
                for t in recent
            ],
        }

    async def detect_anomalies(self, source: str = "csv", context: str = "") -> dict[str, Any]:
        data = await self._load_transactions(source, context)
        if not data:
            return {"success": False, "error": "No transaction data available"}

        alerts: list[dict[str, Any]] = []
        for t in data:
            amount = abs(t.get("amount", 0))
            if amount > 5000:
                alerts.append(
                    {
                        "type": "large_transaction",
                        "severity": "high",
                        "transaction": t,
                        "reason": f"Amount ${amount:.2f} exceeds $5,000 threshold",
                    }
                )
            if (
                "urgent" in t.get("description", "").lower()
                or "immediate" in t.get("description", "").lower()
            ):
                alerts.append(
                    {
                        "type": "urgent_keyword",
                        "severity": "medium",
                        "transaction": t,
                        "reason": "Contains urgency keywords",
                    }
                )

        return {
            "success": True,
            "anomaly_count": len(alerts),
            "anomalies": alerts,
        }

    async def generate_report(self, source: str = "csv", context: str = "") -> dict[str, Any]:
        summary = await self.summarize_transactions(source, context)
        anomalies = await self.detect_anomalies(source, context)

        if not summary.get("success"):
            return summary

        report = f"""# Financial Report
Generated: {time.strftime("%Y-%m-%d %H:%M:%S")}

## Summary
- Total Transactions: {summary["summary"]["total_transactions"]}
- Total Amount: ${summary["summary"]["total_amount"]:,.2f}
- Average Amount: ${summary["summary"]["average_amount"]:,.2f}
- Categories: {summary["summary"]["category_count"]}

## Top Categories
"""
        for cat in summary["top_categories"]:
            report += f"- {cat['category']}: ${cat['amount']:,.2f}\n"

        report += f"\n## Anomalies Detected: {anomalies.get('anomaly_count', 0)}\n"
        for a in anomalies.get("anomalies", []):
            report += f"- [{a['severity'].upper()}] {a['reason']}\n"

        return {
            "success": True,
            "report": report,
            "summary": summary,
            "anomalies": anomalies,
        }

    async def _load_transactions(self, source: str, context: str) -> list[dict[str, Any]]:
        if source == "sample":
            return self._sample_transactions()
        if source == "csv" and context:
            return self._parse_csv(context)
        return self._sample_transactions()

    def _sample_transactions(self) -> list[dict[str, Any]]:
        return [
            {
                "date": "2026-05-20",
                "description": "Grocery Store",
                "amount": -156.32,
                "category": "food",
            },
            {
                "date": "2026-05-20",
                "description": "Gas Station",
                "amount": -45.00,
                "category": "transport",
            },
            {
                "date": "2026-05-19",
                "description": "Salary Deposit",
                "amount": 5200.00,
                "category": "income",
            },
            {
                "date": "2026-05-19",
                "description": "Electric Bill",
                "amount": -142.50,
                "category": "utilities",
            },
            {
                "date": "2026-05-18",
                "description": "Restaurant",
                "amount": -89.40,
                "category": "food",
            },
            {
                "date": "2026-05-18",
                "description": "Amazon Purchase",
                "amount": -234.99,
                "category": "shopping",
            },
            {
                "date": "2026-05-17",
                "description": "URGENT: Wire Transfer",
                "amount": -12000.00,
                "category": "transfer",
            },
            {
                "date": "2026-05-17",
                "description": "Netflix Subscription",
                "amount": -15.99,
                "category": "entertainment",
            },
            {
                "date": "2026-05-16",
                "description": "Freelance Payment",
                "amount": 850.00,
                "category": "income",
            },
            {
                "date": "2026-05-16",
                "description": "Pharmacy",
                "amount": -32.50,
                "category": "health",
            },
            {
                "date": "2026-05-15",
                "description": "Internet Bill",
                "amount": -79.99,
                "category": "utilities",
            },
            {
                "date": "2026-05-15",
                "description": "IMPORTANT: Tax Payment",
                "amount": -3500.00,
                "category": "tax",
            },
        ]

    def _parse_csv(self, csv_text: str) -> list[dict[str, Any]]:
        result: list[dict[str, Any]] = []
        reader = csv.DictReader(io.StringIO(csv_text))
        for row in reader:
            try:
                result.append(
                    {
                        "date": row.get("date", ""),
                        "description": row.get("description", ""),
                        "amount": float(row.get("amount", 0)),
                        "category": row.get("category", "uncategorized"),
                    }
                )
            except (ValueError, KeyError):
                continue
        return result

    async def shutdown(self) -> None:
        await self._browser.close()
