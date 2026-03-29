"""
Spending Analysis Service - Pure Python implementation
"""
from datetime import datetime, timedelta
from typing import List, Dict, Any
from collections import defaultdict
import statistics

from ..models.transaction import Transaction


class SpendingAnalyzer:
    """Analyzes spending patterns from transactions"""

    def analyze_spending(self, transactions: List[Transaction]) -> Dict[str, Any]:
        """Generate comprehensive spending analysis"""
        if not transactions:
            return self._empty_analysis()

        # Current month
        now = datetime.now()
        current_month_start = datetime(now.year, now.month, 1)

        # Previous month
        if now.month == 1:
            prev_month_start = datetime(now.year - 1, 12, 1)
        else:
            prev_month_start = datetime(now.year, now.month - 1, 1)

        current_month_txns = [
            t for t in transactions
            if t.date >= current_month_start
        ]

        prev_month_txns = [
            t for t in transactions
            if prev_month_start <= t.date < current_month_start
        ]

        # Calculate totals
        current_spending = sum(t.amount for t in current_month_txns if t.type == "expense")
        prev_spending = sum(t.amount for t in prev_month_txns if t.type == "expense")

        # Category breakdown
        category_spending = defaultdict(float)
        for t in current_month_txns:
            if t.type == "expense":
                category_spending[t.category] += t.amount

        # Trend calculation
        month_over_month_change = 0
        if prev_spending > 0:
            month_over_month_change = ((current_spending - prev_spending) / prev_spending) * 100

        # Top spending categories
        sorted_categories = sorted(
            category_spending.items(),
            key=lambda x: x[1],
            reverse=True
        )

        # Insights
        insights = self._generate_insights(
            current_spending, prev_spending, sorted_categories, current_month_txns
        )

        return {
            "total_spent_this_month": round(current_spending, 2),
            "total_spent_last_month": round(prev_spending, 2),
            "month_over_month_change": round(month_over_month_change, 1),
            "category_breakdown": [
                {"category": cat, "amount": round(amt, 2), "percentage": round(amt/current_spending*100, 1) if current_spending > 0 else 0}
                for cat, amt in sorted_categories[:10]
            ],
            "insights": insights,
            "top_merchants": self._get_top_merchants(current_month_txns),
            "transaction_count": len(current_month_txns)
        }

    def _generate_insights(self, current: float, previous: float,
                          categories: List[tuple], transactions: List[Transaction]) -> List[str]:
        """Generate spending insights"""
        insights = []

        # Spending trend
        if previous > 0:
            change = ((current - previous) / previous) * 100
            if change > 20:
                insights.append(f"Your spending increased by {change:.0f}% compared to last month")
            elif change < -10:
                insights.append(f"Great job! Your spending decreased by {abs(change):.0f}% from last month")

        # Category insights
        if categories:
            top_category = categories[0]
            insights.append(f"Your top spending category is {top_category[0]} at ${top_category[1]:.2f}")

        # Large transactions
        large_txns = [t for t in transactions if t.amount > 200 and t.type == "expense"]
        if len(large_txns) >= 3:
            insights.append(f"You had {len(large_txns)} transactions over $200 this month")

        return insights

    def _get_top_merchants(self, transactions: List[Transaction]) -> List[Dict]:
        """Get top merchants by spending"""
        merchant_spending = defaultdict(float)
        for t in transactions:
            if t.type == "expense":
                merchant_spending[t.merchant] += t.amount

        sorted_merchants = sorted(
            merchant_spending.items(),
            key=lambda x: x[1],
            reverse=True
        )

        return [
            {"merchant": m, "amount": round(a, 2)}
            for m, a in sorted_merchants[:5]
        ]

    def _empty_analysis(self) -> Dict[str, Any]:
        return {
            "total_spent_this_month": 0,
            "total_spent_last_month": 0,
            "month_over_month_change": 0,
            "category_breakdown": [],
            "insights": ["No transactions found"],
            "top_merchants": [],
            "transaction_count": 0
        }

    def answer_query(self, query: str, transactions: List[Transaction]) -> str:
        """Answer natural language queries about spending"""
        query_lower = query.lower()

        if "increase" in query_lower or "more" in query_lower:
            return self._explain_spending_change(transactions)
        elif "top" in query_lower or "most" in query_lower or "highest" in query_lower:
            return self._explain_top_spending(transactions)
        elif "category" in query_lower:
            return self._explain_categories(transactions)
        elif "merchant" in query_lower or "where" in query_lower:
            return self._explain_merchants(transactions)
        else:
            return self._explain_spending_change(transactions)

    def _explain_spending_change(self, transactions: List[Transaction], language: str = "en") -> str:
        """Explain why spending changed"""
        now = datetime.now()
        current_month_start = datetime(now.year, now.month, 1)

        if now.month == 1:
            prev_month_start = datetime(now.year - 1, 12, 1)
            prev_month_end = current_month_start
        else:
            prev_month_start = datetime(now.year, now.month - 1, 1)
            prev_month_end = current_month_start

        current_expenses = [t for t in transactions
                          if t.date >= current_month_start and t.type == "expense"]
        prev_expenses = [t for t in transactions
                        if prev_month_start <= t.date < prev_month_end and t.type == "expense"]

        current_total = sum(t.amount for t in current_expenses)
        prev_total = sum(t.amount for t in prev_expenses)

        if language == "hi":
            # Hindi response
            if prev_total == 0:
                return f"इस महीने आपने ₹{current_total:.2f} खर्च किया। तुलना के लिए पिछले महीने का डेटा उपलब्ध नहीं है।"

            change_pct = ((current_total - prev_total) / prev_total) * 100
            direction_hi = "बढ़ा" if change_pct > 0 else "घटा"
            response = f"आपका खर्च इस महीने {abs(change_pct):.0f}% {direction_hi} है (₹{current_total:.2f} बनाम पिछले महीने ₹{prev_total:.2f})।"
            return response

        # English response
        if prev_total == 0:
            return f"This month you've spent ${current_total:.2f}. I don't have data from last month to compare."

        change_pct = ((current_total - prev_total) / prev_total) * 100

        # Find biggest category change
        current_by_category = defaultdict(float)
        prev_by_category = defaultdict(float)

        for t in current_expenses:
            current_by_category[t.category] += t.amount
        for t in prev_expenses:
            prev_by_category[t.category] += t.amount

        # Find biggest category change (increase or decrease)
        biggest_change_cat = None
        biggest_change_amt = 0

        # Check all categories from both months
        all_categories = set(current_by_category.keys()) | set(prev_by_category.keys())

        for cat in all_categories:
            curr_amt = current_by_category.get(cat, 0)
            prev_amt = prev_by_category.get(cat, 0)
            change_amt = abs(curr_amt - prev_amt)

            if change_amt > abs(biggest_change_amt):
                biggest_change_amt = curr_amt - prev_amt  # Keep sign (positive=increase, negative=decrease)
                biggest_change_cat = (cat, curr_amt, prev_amt)

        # Build response
        direction = "up" if change_pct > 0 else "down"
        response = f"Your spending is {abs(change_pct):.0f}% {direction} this month (${current_total:.2f} vs ${prev_total:.2f} last month)."

        # Add category detail if significant
        if biggest_change_cat:
            cat_name, curr, prev = biggest_change_cat
            if abs(biggest_change_amt) > 50:  # Only mention if change is > $50
                cat_direction = "increased" if biggest_change_amt > 0 else "decreased"
                cat_pct = abs((biggest_change_amt / prev * 100)) if prev > 0 else float('inf')

                if cat_pct == float('inf'):
                    response += f"\n\nNotable: Your {cat_name} spending went from $0 to ${curr:.2f} this month."
                elif cat_pct > 20:
                    response += f"\n\nNotable change: {cat_name} spending {cat_direction} by {cat_pct:.0f}% (${prev:.2f} → ${curr:.2f})."
                else:
                    response += f"\n\nBiggest change: {cat_name} spending {cat_direction} by ${abs(biggest_change_amt):.2f}."

        return response

    def _explain_top_spending(self, transactions: List[Transaction]) -> str:
        """Explain top spending areas"""
        now = datetime.now()
        current_month_start = datetime(now.year, now.month, 1)
        current_expenses = [t for t in transactions
                          if t.date >= current_month_start and t.type == "expense"]

        by_category = defaultdict(float)
        for t in current_expenses:
            by_category[t.category] += t.amount

        sorted_cats = sorted(by_category.items(), key=lambda x: x[1], reverse=True)

        if not sorted_cats:
            return "No spending data available for this month."

        response = "Your top spending categories this month:\n"
        for i, (cat, amt) in enumerate(sorted_cats[:5], 1):
            response += f"{i}. {cat}: ${amt:.2f}\n"

        return response.strip()

    def _explain_categories(self, transactions: List[Transaction]) -> str:
        """Explain category breakdown"""
        return self._explain_top_spending(transactions)

    def _explain_merchants(self, transactions: List[Transaction]) -> str:
        """Explain merchant spending"""
        now = datetime.now()
        current_month_start = datetime(now.year, now.month, 1)
        current_expenses = [t for t in transactions
                          if t.date >= current_month_start and t.type == "expense"]

        by_merchant = defaultdict(float)
        for t in current_expenses:
            by_merchant[t.merchant] += t.amount

        sorted_merchants = sorted(by_merchant.items(), key=lambda x: x[1], reverse=True)

        if not sorted_merchants:
            return "No merchant data available for this month."

        response = "Your top merchants this month:\n"
        for i, (merch, amt) in enumerate(sorted_merchants[:5], 1):
            response += f"{i}. {merch}: ${amt:.2f}\n"

        return response.strip()
