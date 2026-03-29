"""
API Routes for AI Personal Finance Agent - User-specific with auth
"""
from fastapi import APIRouter, HTTPException, UploadFile, File, Depends
from typing import List, Dict, Optional
from datetime import datetime
import csv
import io
import uuid
from sqlalchemy.orm import Session

from ..db.database import get_db
from ..api.deps import get_current_active_user
from ..models.user import User
from ..models.transaction_db import TransactionDB
from ..services.analysis import SpendingAnalyzer
from ..services.anomaly_detector import AnomalyDetector
from ..services.budget_suggestions import BudgetSuggester
from ..services.nlq_service import NLQService
from ..schemas.transaction import (
    TransactionCreate, TransactionUpdate, QueryRequest,
    ChatMessage, TransactionResponse, TransactionList
)
from ..data_generator import generate_sample_transactions

router = APIRouter(prefix="/transactions", tags=["Transactions"])

# Service instances
analyzer = SpendingAnalyzer()
anomaly_detector = AnomalyDetector()
budget_suggester = BudgetSuggester()
nlq_service = NLQService()


def get_user_transactions_query(db: Session, user_id: str):
    """Get base query for user's transactions"""
    return db.query(TransactionDB).filter(TransactionDB.user_id == user_id)


# ============ Transaction Management ============

@router.get("/", response_model=TransactionList)
def get_transactions(
    limit: int = 50,
    offset: int = 0,
    account_id: Optional[str] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get current user's transactions"""
    query = get_user_transactions_query(db, current_user.id)

    if account_id:
        query = query.filter(TransactionDB.account_id == account_id)

    total = query.count()
    transactions = query.order_by(TransactionDB.date.desc()).offset(offset).limit(limit).all()

    return {
        "transactions": [t.to_dict() for t in transactions],
        "total_count": total
    }


@router.get("/{transaction_id}", response_model=TransactionResponse)
def get_transaction(
    transaction_id: str,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get a specific transaction"""
    txn = get_user_transactions_query(db, current_user.id).filter(
        TransactionDB.id == transaction_id
    ).first()

    if not txn:
        raise HTTPException(status_code=404, detail="Transaction not found")

    return txn.to_dict()


@router.post("/", response_model=TransactionResponse, status_code=201)
def create_transaction(
    txn: TransactionCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Add a new transaction for current user"""
    # Parse date
    try:
        if ' ' in txn.date:
            date_obj = datetime.strptime(txn.date, "%Y-%m-%d %H:%M")
        else:
            date_obj = datetime.strptime(txn.date, "%Y-%m-%d")
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid date format. Use YYYY-MM-DD or YYYY-MM-DD HH:MM")

    # Create transaction
    new_txn = TransactionDB(
        id=f"txn_{uuid.uuid4().hex[:8]}",
        user_id=current_user.id,
        account_id=txn.account_id,
        date=date_obj,
        merchant=txn.merchant,
        category=txn.category.lower(),
        amount=abs(txn.amount),
        type=txn.type.lower(),
        description=txn.description or f"{txn.type.title()}: {txn.merchant}"
    )

    db.add(new_txn)
    db.commit()
    db.refresh(new_txn)

    return new_txn.to_dict()


@router.put("/{transaction_id}", response_model=TransactionResponse)
def update_transaction(
    transaction_id: str,
    txn_update: TransactionUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Update a transaction"""
    txn = get_user_transactions_query(db, current_user.id).filter(
        TransactionDB.id == transaction_id
    ).first()

    if not txn:
        raise HTTPException(status_code=404, detail="Transaction not found")

    # Update fields
    if txn_update.date:
        try:
            if ' ' in txn_update.date:
                txn.date = datetime.strptime(txn_update.date, "%Y-%m-%d %H:%M")
            else:
                txn.date = datetime.strptime(txn_update.date, "%Y-%m-%d")
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid date format")

    if txn_update.merchant:
        txn.merchant = txn_update.merchant
    if txn_update.category:
        txn.category = txn_update.category.lower()
    if txn_update.amount:
        txn.amount = abs(txn_update.amount)
    if txn_update.type:
        txn.type = txn_update.type.lower()
    if txn_update.description:
        txn.description = txn_update.description

    db.commit()
    db.refresh(txn)

    return txn.to_dict()


@router.delete("/{transaction_id}")
def delete_transaction(
    transaction_id: str,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Delete a transaction"""
    txn = get_user_transactions_query(db, current_user.id).filter(
        TransactionDB.id == transaction_id
    ).first()

    if not txn:
        raise HTTPException(status_code=404, detail="Transaction not found")

    db.delete(txn)
    db.commit()

    return {
        "success": True,
        "message": "Transaction deleted successfully",
        "deleted_id": transaction_id
    }


@router.post("/upload-csv")
async def upload_csv(
    file: UploadFile = File(...),
    account_id: Optional[str] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Upload transactions from CSV file"""
    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="File must be a CSV")

    try:
        content = await file.read()
        csv_file = io.StringIO(content.decode('utf-8'))
        reader = csv.DictReader(csv_file)

        added_count = 0
        errors = []

        for row_num, row in enumerate(reader, start=2):
            try:
                # Flexible column mapping
                date_str = row.get('date', row.get('Date', row.get('DATE', '')))
                merchant = row.get('merchant', row.get('Merchant', row.get('description', row.get('Description', 'Unknown'))))
                category = row.get('category', row.get('Category', 'other'))
                amount_str = row.get('amount', row.get('Amount', row.get('AMOUNT', '0')))
                txn_type = row.get('type', row.get('Type', 'expense'))

                # Parse date (try multiple formats)
                date_obj = None
                for fmt in ["%Y-%m-%d", "%m/%d/%Y", "%d/%m/%Y", "%Y-%m-%d %H:%M", "%m/%d/%Y %H:%M"]:
                    try:
                        date_obj = datetime.strptime(date_str, fmt)
                        break
                    except ValueError:
                        continue

                if not date_obj:
                    errors.append(f"Row {row_num}: Invalid date format '{date_str}'")
                    continue

                # Parse amount
                try:
                    amount = float(str(amount_str).replace('$', '').replace(',', ''))
                except ValueError:
                    errors.append(f"Row {row_num}: Invalid amount '{amount_str}'")
                    continue

                # Create transaction
                new_txn = TransactionDB(
                    id=f"txn_{uuid.uuid4().hex[:8]}",
                    user_id=current_user.id,
                    account_id=account_id,
                    date=date_obj,
                    merchant=merchant.strip(),
                    category=category.lower().strip(),
                    amount=abs(amount),
                    type=txn_type.lower().strip() if txn_type else ('expense' if amount > 0 else 'income'),
                    description=f"{txn_type.title()}: {merchant}"
                )

                db.add(new_txn)
                added_count += 1

            except Exception as e:
                errors.append(f"Row {row_num}: {str(e)}")

        db.commit()

        return {
            "success": True,
            "message": f"Added {added_count} transactions from CSV",
            "added_count": added_count,
            "errors": errors if errors else None
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to process CSV: {str(e)}")


@router.post("/clear-all")
def clear_all_data(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Clear all user's transactions"""
    query = get_user_transactions_query(db, current_user.id)
    count = query.count()
    query.delete(synchronize_session=False)
    db.commit()

    return {
        "success": True,
        "message": f"All {count} transactions cleared",
        "count": 0
    }


@router.post("/generate-samples")
def generate_sample_data(
    count: int = 50,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Generate sample transactions for demo purposes"""
    sample_transactions = generate_sample_transactions(count)

    added = 0
    for t in sample_transactions:
        new_txn = TransactionDB(
            id=t.id,
            user_id=current_user.id,
            date=t.date,
            merchant=t.merchant,
            category=t.category,
            amount=t.amount,
            type=t.type,
            description=t.description
        )
        db.add(new_txn)
        added += 1

    db.commit()

    return {
        "success": True,
        "message": f"Generated {added} sample transactions",
        "count": added
    }


# ============ Insights & Analysis ============

@router.get("/insights/spending")
def get_spending_insights(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get spending analysis and insights"""
    transactions = get_user_transactions_query(db, current_user.id).all()

    # Convert to Transaction model for analysis service
    from ..models.transaction import Transaction as TransactionModel
    txns = [
        TransactionModel(
            id=t.id,
            date=t.date,
            amount=t.amount,
            merchant=t.merchant,
            category=t.category,
            type=t.type,
            description=t.description
        )
        for t in transactions
    ]

    result = analyzer.analyze_spending(txns)
    return result


@router.get("/insights/categories")
def get_category_breakdown(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get spending by category"""
    result = get_spending_insights(current_user, db)
    return {
        "categories": result.get("category_breakdown", []),
        "total_spent": result.get("total_spent_this_month", 0)
    }


# ============ Fraud Detection ============

@router.get("/fraud/detect")
def detect_fraud(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Detect fraudulent/suspicious transactions"""
    transactions = get_user_transactions_query(db, current_user.id).all()

    from ..models.transaction import Transaction as TransactionModel
    txns = [
        TransactionModel(
            id=t.id,
            date=t.date,
            amount=t.amount,
            merchant=t.merchant,
            category=t.category,
            type=t.type,
            description=t.description
        )
        for t in transactions
    ]

    result = anomaly_detector.detect_anomalies(txns)
    return result


@router.get("/fraud/risk-score")
def get_risk_score(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get fraud risk score"""
    result = detect_fraud(current_user, db)
    risk_level = result.get("risk_level", "low")
    risk_score = result.get("risk_score", 0)

    descriptions = {
        "low": "Your account shows normal activity patterns.",
        "medium": "Some unusual activity detected. Review flagged transactions.",
        "high": "Multiple suspicious activities detected. Please review immediately."
    }

    high_count = len([a for a in result.get("anomalies", []) if a.get("severity") == "high"])
    medium_count = len([a for a in result.get("anomalies", []) if a.get("severity") == "medium"])

    return {
        "score": risk_score,
        "level": risk_level,
        "description": descriptions.get(risk_level, ""),
        "high_severity_count": high_count,
        "medium_severity_count": medium_count
    }


@router.get("/fraud/alerts")
def get_fraud_alerts(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get fraud alerts"""
    result = detect_fraud(current_user, db)

    alerts = []
    for a in result.get("anomalies", []):
        alerts.append({
            "transaction_id": a.get("transaction_id", ""),
            "severity": a.get("severity", "medium"),
            "reason": a.get("message", "Alert"),
            "suggested_action": a.get("details", "Please review this transaction.")
        })

    return {
        "alerts": alerts,
        "count": len(alerts)
    }


# ============ Budget ============

@router.get("/budget/suggestions")
def get_budget_suggestions(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get budget recommendations"""
    transactions = get_user_transactions_query(db, current_user.id).all()

    from ..models.transaction import Transaction as TransactionModel
    txns = [
        TransactionModel(
            id=t.id,
            date=t.date,
            amount=t.amount,
            merchant=t.merchant,
            category=t.category,
            type=t.type,
            description=t.description
        )
        for t in transactions
    ]

    result = budget_suggester.generate_budget(txns)

    suggestions = []
    for budget in result.get("category_budgets", []):
        current = budget.get("current_average", 0)
        suggested = budget.get("suggested_budget", 0)
        suggestions.append({
            "category": budget.get("category", ""),
            "current_spending": current,
            "suggested_budget": suggested,
            "reasoning": f"Based on your spending pattern, reducing {budget.get('category', '')} spending could save ${budget.get('reduction_target', 0):.2f}/month.",
            "potential_savings": current - suggested if current > suggested else 0
        })

    return {
        "suggestions": suggestions,
        "total_potential_savings": sum(s.get("potential_savings", 0) for s in suggestions)
    }


@router.get("/budget/plan")
def get_budget_plan(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get budget plan"""
    transactions = get_user_transactions_query(db, current_user.id).all()

    from ..models.transaction import Transaction as TransactionModel
    txns = [
        TransactionModel(
            id=t.id,
            date=t.date,
            amount=t.amount,
            merchant=t.merchant,
            category=t.category,
            type=t.type,
            description=t.description
        )
        for t in transactions
    ]

    result = budget_suggester.generate_budget(txns)
    analysis = result.get("analysis", {})

    monthly_income = analysis.get("average_monthly_income", 0)
    monthly_spending = analysis.get("average_monthly_spending", 0)

    needs = monthly_spending * 0.6
    wants = monthly_spending * 0.4
    savings = monthly_income - monthly_spending

    return {
        "monthly_income": monthly_income,
        "current_allocation": {
            "needs": needs,
            "wants": wants,
            "current_savings": savings
        },
        "recommended_allocation": {
            "needs": monthly_income * 0.5,
            "wants": monthly_income * 0.3,
            "savings": monthly_income * 0.2
        },
        "savings_potential": max(0, monthly_income * 0.2 - savings)
    }


# ============ Natural Language Query ============

@router.post("/query")
def process_query(
    request: QueryRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Process natural language query"""
    transactions = get_user_transactions_query(db, current_user.id).all()

    from ..models.transaction import Transaction as TransactionModel
    txns = [
        TransactionModel(
            id=t.id,
            date=t.date,
            amount=t.amount,
            merchant=t.merchant,
            category=t.category,
            type=t.type,
            description=t.description
        )
        for t in transactions
    ]

    response = nlq_service.process_query(request.query, txns, language=request.language)
    return {
        "query": request.query,
        "response": response,
        "timestamp": datetime.now().isoformat()
    }


@router.post("/chat")
def chat_message(
    message: ChatMessage,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Chat interface for the AI agent"""
    return process_query(QueryRequest(query=message.message), current_user, db)


# ============ Dashboard ============

@router.get("/dashboard/summary")
def get_dashboard(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get complete dashboard data"""
    transactions = get_user_transactions_query(db, current_user.id).all()

    from ..models.transaction import Transaction as TransactionModel
    txns = [
        TransactionModel(
            id=t.id,
            date=t.date,
            amount=t.amount,
            merchant=t.merchant,
            category=t.category,
            type=t.type,
            description=t.description
        )
        for t in transactions
    ]

    spending = analyzer.analyze_spending(txns)
    fraud = anomaly_detector.detect_anomalies(txns)
    budget = budget_suggester.generate_budget(txns)

    # Get current month data
    now = datetime.now()
    current_month_start = datetime(now.year, now.month, 1)

    current_expenses = sum(t.amount for t in txns
                          if t.date >= current_month_start and t.type == "expense")
    current_income = sum(t.amount for t in txns
                        if t.date >= current_month_start and t.type == "income")

    return {
        "summary": {
            "total_spent_this_month": round(current_expenses, 2),
            "total_income_this_month": round(current_income, 2),
            "net_flow": round(current_income - current_expenses, 2),
            "transaction_count": len([t for t in txns if t.date >= current_month_start])
        },
        "spending_analysis": spending,
        "security": {
            "risk_level": fraud.get("risk_level", "low"),
            "risk_score": fraud.get("risk_score", 0),
            "anomaly_count": fraud.get("anomaly_count", 0),
            "alerts": fraud.get("anomalies", [])[:3]
        },
        "budget": {
            "suggested_budget": budget.get("total_monthly_budget", 0),
            "suggested_savings": budget.get("suggested_savings", 0),
            "suggestions": budget.get("suggestions", [])[:3]
        },
        "recent_transactions": [
            {
                "id": t.id,
                "date": t.date.strftime("%Y-%m-%d %H:%M"),
                "merchant": t.merchant,
                "category": t.category,
                "amount": t.amount,
                "type": t.type
            }
            for t in txns[:10]
        ]
    }


# ============ Categories ============

@router.get("/categories/list")
def get_categories():
    """Get list of available categories"""
    categories = [
        {"id": "food", "name": "Food & Dining", "icon": "fa-utensils"},
        {"id": "transport", "name": "Transportation", "icon": "fa-car"},
        {"id": "shopping", "name": "Shopping", "icon": "fa-shopping-bag"},
        {"id": "entertainment", "name": "Entertainment", "icon": "fa-film"},
        {"id": "utilities", "name": "Utilities", "icon": "fa-bolt"},
        {"id": "healthcare", "name": "Healthcare", "icon": "fa-heartbeat"},
        {"id": "education", "name": "Education", "icon": "fa-graduation-cap"},
        {"id": "travel", "name": "Travel", "icon": "fa-plane"},
        {"id": "income", "name": "Income", "icon": "fa-arrow-down"},
        {"id": "other", "name": "Other", "icon": "fa-circle"}
    ]
    return {"categories": categories}
