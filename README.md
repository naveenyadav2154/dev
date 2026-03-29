# AI Personal Finance Agent

An AI-powered personal finance assistant that analyzes your transactions, explains spending patterns, detects anomalies, and predicts upcoming expenses.

![AI Finance Agent](screenshot.png)

## Features

### 1. Spending Insights
- Monthly spending summary with category breakdown
- Month-over-month spending comparison
- Top merchant analysis
- Category-wise trend detection (increasing/decreasing/stable)

### 2. Fraud & Anomaly Detection
- **Amount-based detection**: Flags transactions significantly higher than usual
- **Velocity detection**: Identifies rapid successive transactions (card testing)
- **Time-based detection**: Alerts on unusual hour transactions
- **Merchant pattern detection**: Flags first-time large purchases
- **Risk scoring**: Overall fraud risk assessment

### 3. Budget Suggestions
- AI-generated budget recommendations based on spending history
- 50/30/20 rule guidance (Needs/Wants/Savings)
- Category-specific optimization tips
- Potential savings calculations

### 4. Natural Language Queries
Ask questions like:
- "Why did my spending increase this month?"
- "How much did I spend on food?"
- "Any suspicious transactions?"
- "Show me my top spending categories"
- "What are my upcoming bills?"

## Tech Stack

- **Backend**: Python, FastAPI
- **Frontend**: HTML, CSS, JavaScript (Vanilla)
- **AI/ML**: Statistical analysis, pattern recognition
- **Optional**: Claude API for enhanced natural language responses

## Quick Start

### 1. Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 2. Start the Backend Server

```bash
python startup.py
```

Or manually:
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 3. Open the Frontend

Open `backend/frontend/index.html` in your web browser.

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/dashboard` | GET | Complete dashboard data |
| `/api/transactions` | GET | List all transactions |
| `/api/insights/spending-summary` | GET | Spending summary |
| `/api/insights/category` | GET | Category insights |
| `/api/insights/anomalies` | GET | Spending anomalies |
| `/api/insights/predictions` | GET | Upcoming expense predictions |
| `/api/fraud/alerts` | GET | Fraud detection alerts |
| `/api/fraud/risk-score` | GET | Overall risk score |
| `/api/budget/suggestions` | GET | AI budget suggestions |
| `/api/budget/plan` | GET | 50/30/20 budget plan |
| `/api/query` | POST | Natural language query |

## Demo Queries to Try

1. **"Why did my spending increase this month?"**
   - AI analyzes category changes and identifies the biggest increase

2. **"Show me my top spending categories"**
   - Displays ranked list of spending by category

3. **"Any suspicious transactions?"**
   - Checks for fraud indicators and unusual patterns

4. **"How much did I spend on food?"**
   - Category-specific spending query

5. **"What are my upcoming bills?"**
   - Predicts recurring expenses based on historical patterns

## Project Structure

```
backend/
├── main.py                 # FastAPI application entry point
├── startup.py              # Helper script to start the server
├── requirements.txt        # Python dependencies
├── app/
│   ├── models/
│   │   └── transaction.py  # Data models
│   ├── services/
│   │   ├── data_generator.py    # Sample transaction generator
│   │   ├── spending_insights.py # Spending analysis
│   │   ├── fraud_detection.py   # Fraud detection algorithms
│   │   ├── budget_service.py    # Budget recommendations
│   │   └── nlq_handler.py       # Natural language query processing
│   └── api/
│       └── routes.py       # API endpoints
└── frontend/
    ├── index.html          # Main UI
    ├── styles.css          # Styling
    └── app.js              # Frontend logic
```

## Optional: Claude API Integration

To enable enhanced natural language responses with Claude:

1. Get an API key from [Anthropic](https://www.anthropic.com)
2. Set the environment variable:
   ```bash
   export ANTHROPIC_API_KEY="your-api-key"
   ```
3. Restart the server

Without the API key, the system uses rule-based responses which work great for demo purposes.

## How It Works

### Data Generation
The system generates realistic 3-month transaction history including:
- Recurring payments (Netflix, utilities, salary)
- Random daily transactions
- Intentional anomalies for fraud detection demo

### Fraud Detection
Uses statistical analysis and pattern matching:
- Z-score analysis for amount anomalies
- Time-window velocity checks
- Behavioral profiling

### Budget Suggestions
Analyzes 3-month history to recommend:
- Realistic budget limits per category
- 50/30/20 allocation guidance
- Specific money-saving tips

### Natural Language
Intent classification + context retrieval:
1. Classify user query intent
2. Retrieve relevant financial context
3. Generate human-friendly response

## License

MIT License