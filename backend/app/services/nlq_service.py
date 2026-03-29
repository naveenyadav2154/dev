"""
Natural Language Query Service - Uses local analysis (no external API)
"""
from typing import List, Optional
from ..models.transaction import Transaction
from .analysis import SpendingAnalyzer
from .anomaly_detector import AnomalyDetector
from .budget_suggestions import BudgetSuggester


class NLQService:
    """Process natural language queries about finances"""

    # Hindi translations for common phrases
    HI_TRANSLATIONS = {
        "No spending in": "इस महीने खर्च नहीं हुआ",
        "this month or last month": "इस महीने या पिछले महीने",
        "This month you spent": "इस महीने आपने खर्च किया",
        "transactions": "लेन-देन",
        "No spending last month to compare": "तुलना के लिए पिछले महीने कोई खर्च नहीं",
        "Your": "आपके",
        "spending": "खर्च",
        "increased": "बढ़ गया",
        "decreased": "घट गया",
        "by": "",
        "from last month": "पिछले महीने की तुलना में",
        "This month": "इस महीने",
        "Last month": "पिछले महीने",
        "Difference": "अंतर",
        "across": "कुल",
        "avg": "औसत",
        "per transaction": "प्रति लेन-देन",
        "No suspicious activity detected": "कोई संदिग्ध गतिविधि नहीं मिली",
        "Your transactions look normal": "आपके लेन-देन सामान्य दिखते हैं",
        "Risk Level": "जोखिम स्तर",
        "Found": "मिले",
        "potential issues": "संभावित समस्याएं",
        "Recommendation": "सुझाव",
        "Review these transactions": "इन लेन-देन की समीक्षा करें",
        "contact your bank": "अपने बैंक से संपर्क करें",
        "if you don't recognize them": "यदि आप उन्हें नहीं पहचानते",
        "Suggested Monthly Budget": "सुझाई गई मासिक बजट",
        "Potential Monthly Savings": "संभावित मासिक बचत",
        "Recommendations": "सुझाव",
        "This month's income": "इस महीने की आय",
        "Last month's income": "पिछले महीने की आय",
        "Change": "परिवर्तन",
        "vs": "बनाम",
        "spent": "खर्च किया",
    }

    def __init__(self):
        self.analyzer = SpendingAnalyzer()
        self.anomaly_detector = AnomalyDetector()
        self.budget_suggester = BudgetSuggester()
        self.language = "en"

    def _t(self, text: str) -> str:
        """Translate text if language is Hindi"""
        if self.language != "hi":
            return text
        # Try exact match first
        if text in self.HI_TRANSLATIONS:
            return self.HI_TRANSLATIONS[text]
        # Try to replace partial matches
        result = text
        for en, hi in self.HI_TRANSLATIONS.items():
            result = result.replace(en, hi)
        return result

    def process_query(self, query: str, transactions: List[Transaction], language: str = "en") -> str:
        """
        Process a natural language query and return a response.
        Uses rule-based intent matching instead of external API.
        """
        self.language = language or "en"
        """
        Process a natural language query and return a response.
        Uses rule-based intent matching instead of external API.
        """
        query_lower = query.lower().strip()

        # Intent detection - order matters! More specific checks first

        # Merchant queries (check early if specific merchant keywords present)
        if "merchant" in query_lower or "merchants" in query_lower:
            return self._answer_merchant_spending(query, transactions)

        # Category-specific queries (check this before general spending)
        elif self._is_category_query(query_lower):
            return self._answer_category_spending(query, transactions)

        # Fraud/suspicious queries
        elif self._is_fraud_query(query_lower):
            return self._answer_fraud_check(transactions)

        # Budget-related queries
        elif self._is_budget_query(query_lower):
            return self._answer_budget_suggestion(transactions)

        # Top/highest spending queries
        elif self._is_top_spending_query(query_lower):
            return self._answer_top_spending(transactions)

        # Income vs expenses queries (check before general income query)
        elif self._is_income_expense_query(query_lower):
            return self._answer_income_expense(transactions)

        # Income queries
        elif self._is_income_query(query_lower):
            return self._answer_income(transactions)

        # Merchant queries
        elif self._is_merchant_query(query_lower):
            return self._answer_merchant_spending(query, transactions)

        # Merchant/top spending location queries
        elif self._is_merchant_query(query_lower) or ("where" in query_lower and "spend" in query_lower):
            return self._answer_merchant_spending(query, transactions)

        # Savings tips queries
        elif self._is_savings_query(query_lower):
            return self._answer_savings_tips(transactions)

        # General spending change queries (check this last)
        elif self._is_spending_increase_query(query_lower):
            return self._answer_spending_increase(transactions)

        elif self._is_comparison_query(query_lower):
            return self._answer_comparison(transactions)

        else:
            # Default to general spending analysis
            return self._answer_spending_increase(transactions)

    # ===== Intent Detection =====

    def _is_spending_increase_query(self, query: str) -> bool:
        keywords = ["increase", "more", "up", "higher", "rise", "growing", "change", "why"]
        return any(k in query for k in keywords) and "spend" in query

    def _is_category_query(self, query: str) -> bool:
        keywords = ["category", "categories", "food", "groceries", "dining", "shopping",
                   "entertainment", "transport", "utilities", "rent", "health", "healthcare",
                   "travel", "education", "other"]
        return any(k in query for k in keywords)

    def _is_top_spending_query(self, query: str) -> bool:
        keywords = ["top", "most", "highest", "biggest", "largest", "where"]
        return any(k in query for k in keywords)

    def _is_fraud_query(self, query: str) -> bool:
        keywords = ["fraud", "suspicious", "anomaly", "unusual", "strange", "weird", "scam"]
        return any(k in query for k in keywords)

    def _is_budget_query(self, query: str) -> bool:
        keywords = ["budget", "save", "saving", "limit", "reduce", "cut", "recommendation"]
        return any(k in query for k in keywords)

    def _is_comparison_query(self, query: str) -> bool:
        keywords = ["compare", "last month", "previous", "vs", "versus", "month over month"]
        return any(k in query for k in keywords)

    def _is_income_query(self, query: str) -> bool:
        keywords = ["income", "earned", "salary", "deposit", "received", "money in"]
        return any(k in query for k in keywords)

    def _is_merchant_query(self, query: str) -> bool:
        keywords = ["merchant", "store", "shop", "amazon", "walmart", "restaurant", "where"]
        return any(k in query for k in keywords)

    def _is_income_expense_query(self, query: str) -> bool:
        keywords = ["income vs", "income and expense", "compare income", "earning vs spending",
                   "आय बनाम", "आय और व्यय"]
        return any(k in query for k in keywords)

    def _is_savings_query(self, query: str) -> bool:
        keywords = ["save money", "savings tips", "how can i save", "save more",
                   "reduce spending", "cut expenses", "बचत", "पैसे बचाएं"]
        return any(k in query for k in keywords)

    # ===== Response Generators =====

    def _translate_response(self, response: str) -> str:
        """Translate response if language is Hindi"""
        if self.language != "hi":
            return response

        result = response

        # Step 1: Full sentence translations (order matters - longer first)
        sentence_translations = [
            # Complete sentences from analysis.py
            ("This month you've spent ", "इस महीने आपने "),
            (". I don't have data from last month to compare.", " खर्च किया। तुलना के लिए पिछले महीने का डेटा उपलब्ध नहीं है।"),
            ("Your spending is ", "आपका खर्च "),
            (" up this month (", " इस महीने बढ़ा है ("),
            (" down this month (", " इस महीने घटा है ("),
            (" vs ", " बनाम "),
            (" last month).", " पिछले महीने)।"),
            ("No spending data available for this month.", "इस महीने कोई खर्च डेटा उपलब्ध नहीं है।"),
            ("Your top spending categories this month:", "इस महीने आपकी शीर्ष खर्च श्रेणियां:"),
            ("No merchant data available for this month.", "इस महीने कोई व्यापारी डेटा उपलब्ध नहीं है।"),
            ("Your top merchants this month:", "इस महीने आपके शीर्ष व्यापारी:"),

            # Category-specific queries
            ("No spending in ", "इस महीने "),
            (" this month or last month.", " में कोई खर्च नहीं हुआ इस महीने या पिछले महीने।"),
            (" this month.", " में कोई खर्च नहीं हुआ।"),
            ("This month: $", "इस महीने: ₹"),
            ("Last month: $", "पिछले महीने: ₹"),
            ("Difference: $", "अंतर: ₹"),

            # Fraud
            ("No suspicious activity detected. Your transactions look normal!", "कोई संदिग्ध गतिविधि नहीं मिली। आपके लेन-देन सामान्य दिखते हैं!"),
            ("Risk Level: ", "जोखिम स्तर: "),
            ("Found ", "मिले "),
            (" potential issues:", " संभावित समस्याएं:"),

            # Budget
            ("Suggested Monthly Budget: $", "सुझाई गई मासिक बजट: ₹"),
            ("Potential Monthly Savings: $", "संभावित मासिक बचत: ₹"),
            ("Recommendations:", "सुझाव:"),
            ("This month's income: $", "इस महीने की आय: ₹"),
            ("Last month's income: $", "पिछले महीने की आय: ₹"),
            ("Change: ", "परिवर्तन: "),
        ]

        for en, hi in sentence_translations:
            result = result.replace(en, hi)

        # Step 2: Word/phrase replacements
        word_replacements = [
            # Common phrases
            ("This month", "इस महीने"),
            ("Last month", "पिछले महीने"),

            # Status
            ("Your ", "आपके "),
            ("you've ", "आपने "),
            (" spent", " खर्च किया"),
            ("spending ", "खर्च "),
            ("increased", "बढ़ गया"),
            ("decreased", "घट गया"),
            ("from last month", "पिछले महीने की तुलना में"),
            ("across ", "कुल "),
            ("avg", "औसत"),
            ("per transaction", "प्रति लेन-देन"),
            ("transactions", "लेन-देन"),

            # Categories
            ("category", "श्रेणी"),
            ("categories", "श्रेणियां"),
            ("food", "भोजन"),
            ("transport", "परिवहन"),
            ("shopping", "खरीदारी"),
            ("entertainment", "मनोरंजन"),
            ("utilities", "उपयोगिताएं"),
            ("healthcare", "स्वास्थ्य सेवा"),
            ("education", "शिक्षा"),
            ("travel", "यात्रा"),
            ("other", "अन्य"),
            ("income", "आय"),
            ("expense", "व्यय"),

            # Common words
            ("data", "डेटा"),
        ]

        for en, hi in word_replacements:
            result = result.replace(en, hi)

        # Step 3: Replace $ with ₹ for Hindi
        result = result.replace("$", "₹")

        # Step 4: Replace final periods with Hindi danda (but preserve existing dandas)
        # Only replace the last period in sentences
        result = result.replace(". ", "। ")
        if result.endswith("."):
            result = result[:-1] + "।"

        return result

    def _answer_spending_increase(self, transactions: List[Transaction]) -> str:
        """Answer 'Why did my spending increase?'"""
        response = self.analyzer._explain_spending_change(transactions, self.language)
        return self._translate_response(response)

    def _answer_category_spending(self, query: str, transactions: List[Transaction]) -> str:
        """Answer category-specific queries with month-over-month comparison"""
        from datetime import datetime

        # Extract category from query if mentioned
        categories = ["food", "groceries", "dining", "shopping", "entertainment",
                     "transport", "utilities", "rent", "health", "travel", "healthcare"]

        query_lower = query.lower()
        mentioned_category = None
        for cat in categories:
            if cat in query_lower:
                # Map health to healthcare for consistency
                mentioned_category = "healthcare" if cat == "health" else cat
                break

        now = datetime.now()
        current_month_start = datetime(now.year, now.month, 1)

        if now.month == 1:
            prev_month_start = datetime(now.year - 1, 12, 1)
        else:
            prev_month_start = datetime(now.year, now.month - 1, 1)

        if mentioned_category:
            # Current month
            current_txns = [t for t in transactions
                           if t.date >= current_month_start
                           and t.type == "expense"
                           and mentioned_category in t.category.lower()]

            # Previous month
            prev_txns = [t for t in transactions
                        if prev_month_start <= t.date < current_month_start
                        and t.type == "expense"
                        and mentioned_category in t.category.lower()]

            current_total = sum(t.amount for t in current_txns)
            prev_total = sum(t.amount for t in prev_txns)
            count = len(current_txns)

            if count == 0 and len(prev_txns) == 0:
                return self._translate_response(f"No spending in {mentioned_category} this month or last month.")

            # Check if user asked for difference/comparison
            wants_comparison = any(k in query_lower for k in ["difference", "compare", "last month", "previous", "change", "vs"])

            if wants_comparison:
                if prev_total == 0:
                    return self._translate_response(
                        f"This month you spent ${current_total:.2f} on {mentioned_category} "
                        f"({count} transactions). No spending last month to compare."
                    )

                change = current_total - prev_total
                change_pct = (change / prev_total) * 100

                direction = "increased" if change > 0 else "decreased"
                return self._translate_response(
                    f"Your {mentioned_category} spending {direction} by {abs(change_pct):.1f}% from last month.\n"
                    f"This month: ${current_total:.2f} ({count} transactions)\n"
                    f"Last month: ${prev_total:.2f} ({len(prev_txns)} transactions)\n"
                    f"Difference: ${abs(change):.2f} {direction}"
                )
            else:
                # Just show current month
                if count == 0:
                    return self._translate_response(f"No spending in {mentioned_category} this month.")
                avg_per_txn = current_total / count if count > 0 else 0
                return self._translate_response(
                    f"This month you've spent ${current_total:.2f} on {mentioned_category} "
                    f"across {count} transactions (avg ${avg_per_txn:.2f} per transaction)."
                )

        return self.analyzer._explain_top_spending(transactions)

    def _answer_top_spending(self, transactions: List[Transaction]) -> str:
        """Answer top spending queries"""
        return self._translate_response(self.analyzer._explain_top_spending(transactions))

    def _answer_fraud_check(self, transactions: List[Transaction]) -> str:
        """Answer fraud/suspicious activity queries"""
        result = self.anomaly_detector.detect_anomalies(transactions)

        anomalies = result.get("anomalies", [])
        risk_level = result.get("risk_level", "low")

        if not anomalies:
            return self._translate_response("No suspicious activity detected. Your transactions look normal!")

        response = f"Risk Level: {risk_level.upper()}\n\n"
        response += f"Found {len(anomalies)} potential issues:\n\n"

        for i, a in enumerate(anomalies[:5], 1):
            response += f"{i}. {a['message']}\n"
            response += f"   {a['details']}\n\n"

        if risk_level == "high":
            response += "Recommendation: Review these transactions and contact your bank if you don't recognize them."

        return self._translate_response(response.strip())

    def _answer_budget_suggestion(self, transactions: List[Transaction]) -> str:
        """Answer budget-related queries"""
        budget = self.budget_suggester.generate_budget(transactions)

        suggestions = budget.get("suggestions", [])
        total_budget = budget.get("total_monthly_budget", 0)
        suggested_savings = budget.get("suggested_savings", 0)

        response = f"Suggested Monthly Budget: ${total_budget:.2f}\n"
        response += f"Potential Monthly Savings: ${suggested_savings:.2f}\n\n"

        if suggestions:
            response += "Recommendations:\n"
            for i, s in enumerate(suggestions[:3], 1):
                response += f"{i}. {s}\n"

        return self._translate_response(response.strip())

    def _answer_comparison(self, transactions: List[Transaction]) -> str:
        """Answer month-over-month comparison queries"""
        return self._translate_response(self.analyzer._explain_spending_change(transactions))

    def _answer_income(self, transactions: List[Transaction]) -> str:
        """Answer income queries"""
        from datetime import datetime

        now = datetime.now()
        current_month_start = datetime(now.year, now.month, 1)

        if now.month == 1:
            prev_month_start = datetime(now.year - 1, 12, 1)
            prev_month_end = current_month_start
        else:
            prev_month_start = datetime(now.year, now.month - 1, 1)
            prev_month_end = current_month_start

        current_income = sum(t.amount for t in transactions
                            if t.date >= current_month_start and t.type == "income")
        prev_income = sum(t.amount for t in transactions
                         if prev_month_start <= t.date < prev_month_end and t.type == "income")

        response = f"This month's income: ${current_income:.2f}\n"
        response += f"Last month's income: ${prev_income:.2f}\n"

        if prev_income > 0:
            change = ((current_income - prev_income) / prev_income) * 100
            response += f"Change: {change:+.1f}%"

        return self._translate_response(response.strip())

    def _answer_merchant_spending(self, query: str, transactions: List[Transaction]) -> str:
        """Answer merchant-specific queries"""
        return self._translate_response(self.analyzer._explain_merchants(transactions))

    def _answer_income_expense(self, transactions: List[Transaction]) -> str:
        """Answer income vs expenses comparison"""
        from datetime import datetime

        now = datetime.now()
        current_month_start = datetime(now.year, now.month, 1)

        if now.month == 1:
            prev_month_start = datetime(now.year - 1, 12, 1)
            prev_month_end = current_month_start
        else:
            prev_month_start = datetime(now.year, now.month - 1, 1)
            prev_month_end = current_month_start

        # Current month
        current_income = sum(t.amount for t in transactions
                           if t.date >= current_month_start and t.type == "income")
        current_expense = sum(t.amount for t in transactions
                            if t.date >= current_month_start and t.type == "expense")

        # Previous month
        prev_income = sum(t.amount for t in transactions
                        if prev_month_start <= t.date < prev_month_end and t.type == "income")
        prev_expense = sum(t.amount for t in transactions
                         if prev_month_start <= t.date < prev_month_end and t.type == "expense")

        if self.language == "hi":
            response = f"इस महीने:\n"
            response += f"  आय: ₹{current_income:.2f}\n"
            response += f"  व्यय: ₹{current_expense:.2f}\n"
            response += f"  शेष: ₹{current_income - current_expense:.2f}\n\n"
            response += f"पिछले महीने:\n"
            response += f"  आय: ₹{prev_income:.2f}\n"
            response += f"  व्यय: ₹{prev_expense:.2f}\n"
            response += f"  शेष: ₹{prev_income - prev_expense:.2f}"
        else:
            response = f"This Month:\n"
            response += f"  Income: ${current_income:.2f}\n"
            response += f"  Expenses: ${current_expense:.2f}\n"
            response += f"  Balance: ${current_income - current_expense:.2f}\n\n"
            response += f"Last Month:\n"
            response += f"  Income: ${prev_income:.2f}\n"
            response += f"  Expenses: ${prev_expense:.2f}\n"
            response += f"  Balance: ${prev_income - prev_expense:.2f}"

        return response

    def _answer_savings_tips(self, transactions: List[Transaction]) -> str:
        """Answer savings tips based on spending patterns"""
        from datetime import datetime
        from collections import defaultdict

        now = datetime.now()
        current_month_start = datetime(now.year, now.month, 1)

        # Get current month expenses by category
        current_expenses = [t for t in transactions
                          if t.date >= current_month_start and t.type == "expense"]

        total_spent = sum(t.amount for t in current_expenses)

        # Category breakdown
        by_category = defaultdict(float)
        for t in current_expenses:
            by_category[t.category] += t.amount

        # Sort by amount
        sorted_cats = sorted(by_category.items(), key=lambda x: x[1], reverse=True)

        tips = []

        if self.language == "hi":
            if sorted_cats:
                top_cat, top_amt = sorted_cats[0]
                top_pct = (top_amt / total_spent * 100) if total_spent > 0 else 0

                if top_pct > 40:
                    tips.append(f"आपका {top_pct:.0f}% खर्च {top_cat} पर है। इस श्रेणी में थोड़ी बचत से महत्वपूर्ण अंतर आ सकता है।")

                tips.append("बचत के सुझाव:")
                tips.append("• छोटे, बार-बार होने वाले खर्चों पर नज़र रखें - वे जल्दी जमा हो जाते हैं")
                tips.append("• भोजन पर खर्च कम करने के लिए घर पर खाना बनाएं")
                tips.append("• खरीदारी करने से पहले दरों की तुलना करें")

                if total_spent > 0:
                    tips.append(f"\nइस महीने आपने ₹{total_spent:.2f} खर्च किया। 10% की बचत से आप ₹{total_spent * 0.1:.2f} बचा सकते हैं!")
            else:
                tips.append("बचत के लिए पहले कुछ लेन-देन जोड़ें ताकि मैं आपकी आदतों का विश्लेषण कर सकूं।")
        else:
            if sorted_cats:
                top_cat, top_amt = sorted_cats[0]
                top_pct = (top_amt / total_spent * 100) if total_spent > 0 else 0

                if top_pct > 40:
                    tips.append(f"You're spending {top_pct:.0f}% on {top_cat}. Small reductions here could make a big difference.")

                tips.append("Savings Tips:")
                tips.append("• Track small, frequent expenses - they add up quickly")
                tips.append("• Cook at home more to reduce food spending")
                tips.append("• Compare prices before making purchases")

                if total_spent > 0:
                    tips.append(f"\nYou've spent ${total_spent:.2f} this month. A 10% savings rate would save you ${total_spent * 0.1:.2f}!")
            else:
                tips.append("Add some transactions first so I can analyze your habits for savings opportunities.")

        return "\n".join(tips)
