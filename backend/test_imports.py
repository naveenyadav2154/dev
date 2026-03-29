#!/usr/bin/env python
"""Test all imports work correctly"""
import sys
sys.path.insert(0, 'c:/Users/navya/Downloads/dev/backend')

try:
    print("Testing imports...")

    from app.models.transaction import Transaction
    print("[OK] Transaction model")

    from app.data_generator import generate_sample_transactions
    print("[OK] Data generator")

    txs = generate_sample_transactions(5)
    print(f"[OK] Generated {len(txs)} sample transactions")
    print(f"  First: {txs[0].merchant} - ${txs[0].amount}")

    from app.services.analysis import SpendingAnalyzer
    print("[OK] SpendingAnalyzer")

    from app.services.anomaly_detector import AnomalyDetector
    print("[OK] AnomalyDetector")

    from app.services.budget_suggestions import BudgetSuggester
    print("[OK] BudgetSuggester")

    from app.services.nlq_service import NLQService
    print("[OK] NLQService")

    from app.api.routes import router
    print("[OK] API Routes")

    print("\n[SUCCESS] All imports successful!")

except Exception as e:
    print(f"\n[ERROR] {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
