"""
Budget Suggestions Service - Pure Python
"""
from datetime import datetime, timedelta
from typing import List, Dict, Any
from collections import defaultdict

from ..models.transaction import Transaction


class BudgetSuggester:
    """Provides budget recommendations based on spending history"""

    def __init__(self):
        self.income_categories = ["salary", "deposit", "transfer_in", "refund"]

    def generate_budget(self, transactions: List[Transaction]) -> Dict[str, Any]:
        """Generate budget suggestions"""
        if not transactions:
            return self._empty_budget()

        # Calculate average monthly spending over last 3 months
        monthly_data = self._get_monthly_data(transactions)

        if not monthly_data:
            return self._empty_budget()

        avg_spending = sum(m["expenses"] for m in monthly_data) / len(monthly_data)
        avg_income = sum(m["income"] for m in monthly_data) / len(monthly_data)

        # Category averages
        category_averages = self._get_category_averages(transactions)

        # Generate suggestions
        suggestions = self._generate_suggestions(
            avg_spending, avg_income, category_averages, monthly_data[-1] if monthly_data else {}
        )

        # Create category budgets
        category_budgets = self._create_category_budgets(category_averages)

        return {
            "total_monthly_budget": round(avg_spending * 0.95, 2),  # Suggest 5% reduction
            "suggested_savings": round(max(0, avg_income - avg_spending * 0.95), 2),
            "current_month_spending": round(monthly_data[-1]["expenses"], 2) if monthly_data else 0,
            "category_budgets": category_budgets,
            "suggestions": suggestions,
            "analysis": {
                "average_monthly_income": round(avg_income, 2),
                "average_monthly_spending": round(avg_spending, 2),
                "typical_savings_rate": round((avg_income - avg_spending) / avg_income * 100, 1) if avg_income > 0 else 0
            }
        }

    def _get_monthly_data(self, transactions: List[Transaction]) -> List[Dict]:
        """Aggregate transactions by month"""
        monthly = defaultdict(lambda: {"expenses": 0.0, "income": 0.0})

        for t in transactions:
            month_key = t.date.strftime("%Y-%m")
            if t.type == "expense":
                monthly[month_key]["expenses"] += t.amount
            else:
                monthly[month_key]["income"] += t.amount

        # Get last 3 months
        sorted_months = sorted(monthly.keys())[-3:]
        return [{"month": m, **monthly[m]} for m in sorted_months]

    def _get_category_averages(self, transactions: List[Transaction]) -> Dict[str, float]:
        """Get average spending per category"""
        category_by_month = defaultdict(lambda: defaultdict(float))

        for t in transactions:
            if t.type == "expense":
                month_key = t.date.strftime("%Y-%m")
                category_by_month[month_key][t.category] += t.amount

        if not category_by_month:
            return {}

        # Average across months
        category_totals = defaultdict(list)
        for month_data in category_by_month.values():
            for cat, amt in month_data.items():
                category_totals[cat].append(amt)

        return {
            cat: statistics.mean(amounts) if len(amounts) > 1 else amounts[0]
            for cat, amounts in category_totals.items()
        }

    def _generate_suggestions(self, avg_spending: float, avg_income: float,
                             category_averages: Dict, current_month: Dict) -> List[str]:
        """Generate budget suggestions"""
        suggestions = []

        # Overspending check
        if current_month and current_month.get("expenses", 0) > avg_spending * 1.1:
            over_pct = ((current_month["expenses"] - avg_spending) / avg_spending) * 100
            suggestions.append(f"You're spending {over_pct:.0f}% more than usual this month")

        # Savings rate
        if avg_income > 0:
            savings_rate = (avg_income - avg_spending) / avg_income * 100
            if savings_rate < 10:
                suggestions.append(f"Your savings rate is {savings_rate:.1f}%. Aim for at least 20%")
            elif savings_rate >= 20:
                suggestions.append(f"Great job! You're saving {savings_rate:.1f}% of your income")

        # Category-specific suggestions
        high_categories = [
            (cat, amt) for cat, amt in category_averages.items()
            if amt > avg_spending * 0.25  # Categories over 25% of spending
        ]

        for cat, amt in sorted(high_categories, key=lambda x: x[1], reverse=True)[:2]:
            suggested = amt * 0.9  # 10% reduction
            suggestions.append(f"Consider reducing {cat} spending from ${amt:.0f} to ${suggested:.0f}/month")

        if not suggestions:
            suggestions.append("Your spending looks healthy! Keep it up!")

        return suggestions

    def _create_category_budgets(self, category_averages: Dict[str, float]) -> List[Dict]:
        """Create budget allocations per category"""
        budgets = []
        for cat, avg in sorted(category_averages.items(), key=lambda x: x[1], reverse=True):
            suggested = avg * 0.95  # 5% reduction suggestion
            budgets.append({
                "category": cat,
                "current_average": round(avg, 2),
                "suggested_budget": round(suggested, 2),
                "reduction_target": round(avg * 0.05, 2)
            })
        return budgets[:8]  # Top 8 categories

    def _empty_budget(self) -> Dict[str, Any]:
        return {
            "total_monthly_budget": 0,
            "suggested_savings": 0,
            "current_month_spending": 0,
            "category_budgets": [],
            "suggestions": ["Add more transactions to get budget recommendations"],
            "analysis": {
                "average_monthly_income": 0,
                "average_monthly_spending": 0,
                "typical_savings_rate": 0
            }
        }


# Need to import statistics at top
import statistics