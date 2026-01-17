#!/usr/bin/env python3
"""
Budget Tracker - Personal Finance Dashboard
Track income, expenses, and visualize spending patterns
"""

import os
from datetime import datetime, timedelta
from flask import Flask, render_template, request, jsonify
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "budget-tracker-dev")
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///budget.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


# Models
class Transaction(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    description = db.Column(db.String(200), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    category = db.Column(db.String(50), nullable=False)
    transaction_type = db.Column(db.String(20), nullable=False)  # income or expense
    date = db.Column(db.Date, default=datetime.utcnow().date)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "description": self.description,
            "amount": self.amount,
            "category": self.category,
            "type": self.transaction_type,
            "date": self.date.isoformat() if self.date else None,
        }


class Budget(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    category = db.Column(db.String(50), unique=True, nullable=False)
    monthly_limit = db.Column(db.Float, nullable=False)

    def to_dict(self):
        return {
            "id": self.id,
            "category": self.category,
            "monthly_limit": self.monthly_limit,
        }


# Categories
EXPENSE_CATEGORIES = [
    "Food & Dining",
    "Transportation",
    "Shopping",
    "Entertainment",
    "Bills & Utilities",
    "Healthcare",
    "Housing",
    "Personal",
    "Education",
    "Other",
]

INCOME_CATEGORIES = ["Salary", "Freelance", "Investment", "Gift", "Other"]


# Routes
@app.route("/")
def dashboard():
    return render_template(
        "dashboard.html",
        expense_categories=EXPENSE_CATEGORIES,
        income_categories=INCOME_CATEGORIES,
    )


@app.route("/api/transactions", methods=["GET"])
def get_transactions():
    # Get date range
    days = request.args.get("days", 30, type=int)
    start_date = datetime.utcnow().date() - timedelta(days=days)

    transactions = (
        Transaction.query.filter(Transaction.date >= start_date)
        .order_by(Transaction.date.desc())
        .all()
    )

    return jsonify([t.to_dict() for t in transactions])


@app.route("/api/transactions", methods=["POST"])
def create_transaction():
    data = request.get_json()

    date = datetime.utcnow().date()
    if data.get("date"):
        date = datetime.strptime(data["date"], "%Y-%m-%d").date()

    transaction = Transaction(
        description=data["description"],
        amount=float(data["amount"]),
        category=data["category"],
        transaction_type=data["type"],
        date=date,
    )

    db.session.add(transaction)
    db.session.commit()

    return jsonify(transaction.to_dict()), 201


@app.route("/api/transactions/<int:id>", methods=["DELETE"])
def delete_transaction(id):
    transaction = Transaction.query.get_or_404(id)
    db.session.delete(transaction)
    db.session.commit()
    return jsonify({"success": True})


@app.route("/api/summary")
def get_summary():
    days = request.args.get("days", 30, type=int)
    start_date = datetime.utcnow().date() - timedelta(days=days)

    transactions = Transaction.query.filter(Transaction.date >= start_date).all()

    total_income = sum(t.amount for t in transactions if t.transaction_type == "income")
    total_expenses = sum(
        t.amount for t in transactions if t.transaction_type == "expense"
    )

    # By category
    expenses_by_category = {}
    income_by_category = {}

    for t in transactions:
        if t.transaction_type == "expense":
            expenses_by_category[t.category] = (
                expenses_by_category.get(t.category, 0) + t.amount
            )
        else:
            income_by_category[t.category] = (
                income_by_category.get(t.category, 0) + t.amount
            )

    # Daily spending trend
    daily_spending = {}
    for i in range(days):
        day = (datetime.utcnow().date() - timedelta(days=i)).isoformat()
        daily_spending[day] = 0

    for t in transactions:
        if t.transaction_type == "expense" and t.date:
            day = t.date.isoformat()
            if day in daily_spending:
                daily_spending[day] += t.amount

    return jsonify(
        {
            "total_income": total_income,
            "total_expenses": total_expenses,
            "balance": total_income - total_expenses,
            "savings_rate": (
                round((total_income - total_expenses) / total_income * 100, 1)
                if total_income > 0
                else 0
            ),
            "expenses_by_category": expenses_by_category,
            "income_by_category": income_by_category,
            "daily_spending": [
                {"date": k, "amount": v} for k, v in sorted(daily_spending.items())
            ],
        }
    )


@app.route("/api/budgets", methods=["GET"])
def get_budgets():
    budgets = Budget.query.all()
    return jsonify([b.to_dict() for b in budgets])


@app.route("/api/budgets", methods=["POST"])
def set_budget():
    data = request.get_json()

    budget = Budget.query.filter_by(category=data["category"]).first()
    if budget:
        budget.monthly_limit = float(data["monthly_limit"])
    else:
        budget = Budget(
            category=data["category"], monthly_limit=float(data["monthly_limit"])
        )
        db.session.add(budget)

    db.session.commit()
    return jsonify(budget.to_dict())


@app.route("/seed")
def seed_demo_data():
    """Seed with demo data."""
    Transaction.query.delete()
    Budget.query.delete()

    import random

    today = datetime.utcnow().date()

    # Add income
    incomes = [
        ("Salary", 5000, "Salary", -1),
        ("Freelance project", 800, "Freelance", -5),
        ("Dividend payment", 150, "Investment", -10),
    ]

    for desc, amount, cat, days_ago in incomes:
        t = Transaction(
            description=desc,
            amount=amount,
            category=cat,
            transaction_type="income",
            date=today + timedelta(days=days_ago),
        )
        db.session.add(t)

    # Add expenses
    expenses = [
        ("Grocery shopping", 85.50, "Food & Dining"),
        ("Gas station", 45.00, "Transportation"),
        ("Netflix subscription", 15.99, "Entertainment"),
        ("Electric bill", 120.00, "Bills & Utilities"),
        ("Restaurant dinner", 65.00, "Food & Dining"),
        ("Amazon purchase", 89.99, "Shopping"),
        ("Uber ride", 24.50, "Transportation"),
        ("Coffee shop", 12.00, "Food & Dining"),
        ("Gym membership", 50.00, "Healthcare"),
        ("Phone bill", 80.00, "Bills & Utilities"),
        ("Movie tickets", 35.00, "Entertainment"),
        ("Haircut", 40.00, "Personal"),
        ("Lunch", 18.50, "Food & Dining"),
        ("Books", 45.00, "Education"),
        ("Internet bill", 65.00, "Bills & Utilities"),
    ]

    for desc, amount, cat in expenses:
        t = Transaction(
            description=desc,
            amount=amount,
            category=cat,
            transaction_type="expense",
            date=today - timedelta(days=random.randint(0, 25)),
        )
        db.session.add(t)

    # Add budgets
    budgets = [
        ("Food & Dining", 500),
        ("Transportation", 200),
        ("Entertainment", 150),
        ("Shopping", 300),
        ("Bills & Utilities", 350),
    ]

    for cat, limit in budgets:
        b = Budget(category=cat, monthly_limit=limit)
        db.session.add(b)

    db.session.commit()
    return jsonify({"message": "Demo data seeded"})


# Initialize database
with app.app_context():
    db.create_all()


if __name__ == "__main__":
    print("\n" + "=" * 50)
    print("  💰 Budget Tracker")
    print("=" * 50)
    print("\n  Open: http://localhost:5018")
    print("  Seed demo data: http://localhost:5018/seed")
    print("  Press Ctrl+C to stop\n")
    app.run(debug=True, port=5018)
