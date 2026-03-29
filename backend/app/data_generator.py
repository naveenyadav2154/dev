"""
Generate sample transaction data for testing - Pure Python
"""
import random
from datetime import datetime, timedelta
from typing import List
from .models.transaction import Transaction


def generate_sample_transactions(count: int = 100) -> List[Transaction]:
    """Generate realistic sample transactions"""

    merchants = {
        "food": ["McDonald's", "Starbucks", "Chipotle", "Domino's Pizza", "Subway",
                "KFC", "Burger King", "Panda Express", "Wendy's", "Taco Bell",
                "Whole Foods", "Trader Joe's", "Safeway", "Kroger", "Costco"],
        "shopping": ["Amazon", "Walmart", "Target", "Best Buy", "Costco",
                    "Home Depot", "IKEA", "Nike Store", "Macy's", "Ebay"],
        "entertainment": ["Netflix", "Spotify", "Movie Theater", "Hulu", "Disney+",
                         "Concert Tickets", "Arcade", "Bowling", "Game Store"],
        "transport": ["Uber", "Lyft", "Shell Gas", "Exxon", "BP",
                     "AutoZone", "Car Wash", "Parking", "Toll Road"],
        "utilities": ["Electric Bill", "Water Bill", "Internet", "Phone Bill",
                     "Gas Bill", "Waste Management"],
        "healthcare": ["CVS Pharmacy", "Walgreens", "Doctor Visit", "Dentist",
                  "Gym Membership", "Pharmacy"],
        "other": ["Airbnb", "Hotel", "Airline", "Rental Car", "Travel Agency"],
        "income": ["Salary Deposit", "Freelance Payment", "Tax Refund", "Investment Return",
                  "Cashback Reward"]
    }

    categories = list(merchants.keys())

    transactions = []
    now = datetime.now()

    for i in range(count):
        # Random date within last 3 months
        days_ago = random.randint(0, 90)
        date = now - timedelta(days=days_ago)
        # Add random time
        date = date.replace(
            hour=random.randint(6, 23),
            minute=random.randint(0, 59),
            second=random.randint(0, 59)
        )

        # Determine transaction type
        is_income = random.random() < 0.15  # 15% income

        if is_income:
            category = "income"
            merchant = random.choice(merchants["income"])
            amount = random.choice([
                random.uniform(2000, 5000),  # Salary
                random.uniform(500, 2000),   # Freelance
                random.uniform(50, 500),     # Small refunds
            ])
            txn_type = "income"
        else:
            category = random.choice([c for c in categories if c != "income"])
            merchant = random.choice(merchants[category])

            # Amount based on category
            if category == "food":
                amount = random.uniform(8, 80)
            elif category == "shopping":
                amount = random.uniform(20, 300)
            elif category == "entertainment":
                amount = random.uniform(10, 100)
            elif category == "transport":
                amount = random.uniform(15, 80)
            elif category == "utilities":
                amount = random.uniform(50, 200)
            elif category == "healthcare":
                amount = random.uniform(20, 150)
            elif category == "other":
                amount = random.uniform(100, 800)
            else:
                amount = random.uniform(10, 100)

            txn_type = "expense"

        # Create some patterns (subscriptions)
        if i < 5:  # First 5 are subscriptions on same day
            date = now.replace(day=1, hour=0, minute=0, second=0)
            if i == 0:
                merchant = "Netflix"
                amount = 15.99
            elif i == 1:
                merchant = "Spotify"
                amount = 9.99
            elif i == 2:
                merchant = "Internet"
                amount = 79.99

        # Add some suspicious transactions for demo
        if i == 10:
            date = now - timedelta(days=2)
            date = date.replace(hour=3, minute=30)  # Late night
            amount = 999.99
            merchant = "Unknown Merchant"
        elif i == 11:
            date = now - timedelta(days=2)
            amount = 999.99
            merchant = "Unknown Merchant"  # Duplicate

        transaction = Transaction(
            id=f"txn_{i+1:04d}",
            date=date,
            amount=round(amount, 2),
            merchant=merchant,
            category=category,
            type=txn_type,
            description=f"{txn_type.title()}: {merchant}"
        )

        transactions.append(transaction)

    return sorted(transactions, key=lambda x: x.date, reverse=True)


def get_transactions_by_month(transactions: List[Transaction], year: int, month: int) -> List[Transaction]:
    """Filter transactions by month"""
    return [t for t in transactions if t.date.year == year and t.date.month == month]


def get_category_spending(transactions: List[Transaction]) -> dict:
    """Get spending grouped by category"""
    spending = {}
    for t in transactions:
        if t.type == "expense":
            spending[t.category] = spending.get(t.category, 0) + t.amount
    return spending
