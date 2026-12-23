from flask import Flask, jsonify, request, render_template
from flask_cors import CORS
import os

app = Flask(__name__)

FRONTEND_URL = os.environ.get("FRONTEND_URL", "*")
CORS(app, origins=[FRONTEND_URL] if FRONTEND_URL != "*" else "*")

# Data is kept in a Python list. It resets when server restarts. 
expenses = []
next_id = 1

ALLOWED_CATEGORIES = ["Food", "Transport", "Bills", "Other"]

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/api/expenses", methods=["GET"])
def get_expenses():
    category = request.args.get("category")
    if category:
        filtered = [e for e in expenses if e["category"] == category]
        return jsonify(filtered), 200
    return jsonify(expenses), 200

@app.route("/api/expenses", methods=["POST"])
def add_expense():
    global next_id
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Invalid JSON body"}), 400

    description = data.get("description")
    amount = data.get("amount")
    category = data.get("category")

    # Validation - description
    if not description or not str(description).strip():
        return jsonify({"error": "Description is required"}), 400
    if len(str(description)) > 60:
        return jsonify({"error": "Description must be at most 60 characters"}), 400

    # Validation - amount
    try:
        amount = float(amount)
    except (TypeError, ValueError):
        return jsonify({"error": "Amount must be a number greater than 0"}), 400
    if amount <= 0:
        return jsonify({"error": "Amount must be greater than 0"}), 400

    # Validation - category
    if category not in ALLOWED_CATEGORIES:
        return jsonify({"error": "Category must be one of: Food, Transport, Bills, Other"}), 400

    new_expense = {
        "id": next_id,
        "description": str(description).strip(),
        "amount": amount,
        "category": category
    }
    next_id += 1
    expenses.append(new_expense)
    return jsonify(new_expense), 201

@app.route("/api/expenses/<int:expense_id>", methods=["DELETE"])
def delete_expense(expense_id):
    global expenses
    found = None
    for e in expenses:
        if e["id"] == expense_id:
            found = e
            break
    if not found:
        return jsonify({"error": "Expense not found"}), 404
    expenses = [e for e in expenses if e["id"] != expense_id]
    return jsonify({"message": "Expense deleted"}), 200

@app.route("/api/expenses/summary", methods=["GET"])
def get_summary():
    total = sum(e["amount"] for e in expenses)
    by_category = {}
    for cat in ALLOWED_CATEGORIES:
        by_category[cat] = sum(e["amount"] for e in expenses if e["category"] == cat)
    return jsonify({
        "total": total,
        "by_category": by_category,
        "count": len(expenses)
    }), 200

if __name__ == "__main__":
    app.run(debug=True)