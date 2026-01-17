# Budget Tracker

Personal finance dashboard to track income, expenses, and visualize spending patterns.

## Features

- **Transaction Tracking**: Log income and expenses with categories
- **Visual Analytics**: Charts for spending trends and category breakdown
- **Summary Stats**: Total income, expenses, balance, and savings rate
- **Date Filtering**: View data for last 7, 30, or 90 days
- **Budget Limits**: Set monthly limits per category

## Quick Start

```bash
pip install -r requirements.txt
python app.py
# Open http://localhost:5018
# Visit /seed for demo data
```

## Tech Stack

- Flask + SQLAlchemy
- Chart.js for visualizations
- SQLite database

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/transactions` | GET | List transactions |
| `/api/transactions` | POST | Add transaction |
| `/api/transactions/:id` | DELETE | Delete transaction |
| `/api/summary` | GET | Get financial summary |
| `/api/budgets` | GET/POST | Manage budgets |

---

*Track your money, visualize your habits.*
