"""
Fraud/Anomaly Detection Service - Pure Python
"""
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from collections import defaultdict
import statistics

from ..models.transaction import Transaction


class AnomalyDetector:
    """Detects suspicious transactions and spending anomalies"""

    def __init__(self):
        self.user_patterns = {}

    def detect_anomalies(self, transactions: List[Transaction]) -> Dict[str, Any]:
        """Detect anomalies in transactions"""
        if len(transactions) < 5:
            return {"anomalies": [], "risk_score": 0, "risk_level": "low"}

        anomalies = []

        # 1. Detect unusual amounts
        amount_anomalies = self._detect_amount_anomalies(transactions)
        anomalies.extend(amount_anomalies)

        # 2. Detect unusual locations/times
        time_anomalies = self._detect_time_anomalies(transactions)
        anomalies.extend(time_anomalies)

        # 3. Detect duplicate charges
        duplicate_anomalies = self._detect_duplicates(transactions)
        anomalies.extend(duplicate_anomalies)

        # 4. Detect rapid transactions
        rapid_anomalies = self._detect_rapid_transactions(transactions)
        anomalies.extend(rapid_anomalies)

        # Calculate risk score
        risk_score = self._calculate_risk_score(anomalies, transactions)
        risk_level = self._get_risk_level(risk_score)

        return {
            "anomalies": anomalies,
            "anomaly_count": len(anomalies),
            "risk_score": risk_score,
            "risk_level": risk_level,
            "high_risk_transactions": [a for a in anomalies if a.get("severity") == "high"]
        }

    def _detect_amount_anomalies(self, transactions: List[Transaction]) -> List[Dict]:
        """Detect transactions with unusual amounts"""
        expenses = [t for t in transactions if t.type == "expense" and t.amount > 0]
        if len(expenses) < 5:
            return []

        amounts = [t.amount for t in expenses]
        mean_amt = statistics.mean(amounts)
        std_amt = statistics.stdev(amounts) if len(amounts) > 1 else 0

        anomalies = []
        threshold = mean_amt + (3 * std_amt) if std_amt > 0 else mean_amt * 3

        for t in expenses:
            if t.amount > threshold and t.amount > 100:
                anomalies.append({
                    "transaction_id": t.id,
                    "type": "unusual_amount",
                    "severity": "high" if t.amount > threshold * 1.5 else "medium",
                    "message": f"Unusually high amount: ${t.amount:.2f}",
                    "details": f"This transaction is {t.amount/mean_amt:.1f}x your average (${mean_amt:.2f})",
                    "transaction": t
                })

        return anomalies

    def _detect_time_anomalies(self, transactions: List[Transaction]) -> List[Dict]:
        """Detect transactions at unusual times"""
        anomalies = []

        for t in transactions:
            hour = t.date.hour
            # Late night transactions (2 AM - 5 AM)
            if 2 <= hour <= 5 and t.amount > 50:
                anomalies.append({
                    "transaction_id": t.id,
                    "type": "unusual_time",
                    "severity": "medium",
                    "message": f"Late night transaction at {hour}:00",
                    "details": f"${t.amount:.2f} spent at {t.merchant} during unusual hours",
                    "transaction": t
                })

        return anomalies

    def _detect_duplicates(self, transactions: List[Transaction]) -> List[Dict]:
        """Detect potential duplicate charges"""
        recent = [t for t in transactions
                 if t.date >= datetime.now() - timedelta(days=7)]

        duplicates = []
        seen = {}

        for t in recent:
            key = (t.merchant, round(t.amount, 2), t.date.strftime("%Y-%m-%d"))
            if key in seen:
                duplicates.append({
                    "transaction_id": t.id,
                    "type": "duplicate_charge",
                    "severity": "high",
                    "message": f"Possible duplicate charge at {t.merchant}",
                    "details": f"Two charges of ${t.amount:.2f} at {t.merchant} on {t.date.strftime('%Y-%m-%d')}",
                    "transaction": t,
                    "original_id": seen[key]
                })
            else:
                seen[key] = t.id

        return duplicates

    def _detect_rapid_transactions(self, transactions: List[Transaction]) -> List[Dict]:
        """Detect multiple transactions in short time window"""
        sorted_txns = sorted(transactions, key=lambda x: x.date)
        anomalies = []

        for i, t1 in enumerate(sorted_txns):
            if t1.type != "expense":
                continue

            # Look for transactions within 10 minutes
            window_end = t1.date + timedelta(minutes=10)
            rapid_txns = []

            for t2 in sorted_txns[i+1:]:
                if t2.date > window_end:
                    break
                if t2.type == "expense":
                    rapid_txns.append(t2)

            # Flag if 3+ transactions in 10 minutes
            if len(rapid_txns) >= 2 and t1.amount > 20:
                total = sum(t.amount for t in rapid_txns) + t1.amount
                anomalies.append({
                    "transaction_id": t1.id,
                    "type": "rapid_transactions",
                    "severity": "medium",
                    "message": f"{len(rapid_txns)+1} transactions in 10 minutes",
                    "details": f"Total spent: ${total:.2f} starting at {t1.merchant}",
                    "transaction": t1,
                    "related_transactions": [t.id for t in rapid_txns]
                })

        return anomalies

    def _calculate_risk_score(self, anomalies: List[Dict], transactions: List[Transaction]) -> int:
        """Calculate overall risk score (0-100)"""
        if not anomalies:
            return 0

        score = 0
        for a in anomalies:
            if a["severity"] == "high":
                score += 25
            elif a["severity"] == "medium":
                score += 15
            else:
                score += 5

        return min(score, 100)

    def _get_risk_level(self, score: int) -> str:
        """Convert risk score to level"""
        if score >= 50:
            return "high"
        elif score >= 25:
            return "medium"
        return "low"
