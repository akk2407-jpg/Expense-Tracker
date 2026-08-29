from flask import Flask, jsonify, request, render_template, Response
from expense_manager import ExpenseManager

app = Flask(__name__)

manager = ExpenseManager()


@app.route("/")
def home():
    return render_template("index.html")


# =========================================================
# DASHBOARD
# =========================================================

@app.route("/api/dashboard")
def dashboard():

    month = request.args.get("month")

    if not month:
        return jsonify({
            "error": "Month is required"
        }), 400

    data = manager.get_dashboard(month)

    return jsonify(data)


# =========================================================
# TRANSACTIONS
# =========================================================

@app.route("/api/transactions", methods=["GET"])
def get_transactions():

    month = request.args.get("month")

    transactions = manager.get_transactions(month)

    return jsonify(transactions)


@app.route("/api/transactions", methods=["POST"])
def add_transaction():

    data = request.get_json()

    try:

        transaction = manager.add_transaction(data)

        return jsonify({
            "success": True,
            "message": "Transaction added successfully",
            "transaction": transaction
        }), 201

    except ValueError as error:

        return jsonify({
            "success": False,
            "error": str(error)
        }), 400


@app.route("/api/transactions/<int:transaction_id>", methods=["PUT"])
def update_transaction(transaction_id):

    data = request.get_json()

    try:

        transaction = manager.update_transaction(
            transaction_id,
            data
        )

        return jsonify({
            "success": True,
            "message": "Transaction updated successfully",
            "transaction": transaction
        })

    except ValueError as error:

        return jsonify({
            "success": False,
            "error": str(error)
        }), 400


@app.route("/api/transactions/<int:transaction_id>", methods=["DELETE"])
def delete_transaction(transaction_id):

    try:

        manager.delete_transaction(
            transaction_id
        )

        return jsonify({
            "success": True,
            "message": "Transaction deleted successfully"
        })

    except ValueError as error:

        return jsonify({
            "success": False,
            "error": str(error)
        }), 404


# =========================================================
# BUDGET
# =========================================================

@app.route("/api/budget", methods=["POST"])
def set_budget():

    data = request.get_json()

    try:

        month = data.get("month")
        budget = float(data.get("budget"))

        manager.set_budget(
            month,
            budget
        )

        return jsonify({
            "success": True,
            "message": "Monthly budget updated successfully"
        })

    except (ValueError, TypeError) as error:

        return jsonify({
            "success": False,
            "error": str(error)
        }), 400


# =========================================================
# CATEGORIES
# =========================================================

@app.route("/api/categories")
def categories():

    month = request.args.get("month")

    return jsonify(
        manager.get_category_summary(month)
    )


# =========================================================
# CSV EXPORT
# =========================================================

@app.route("/api/export")
def export_csv():

    month = request.args.get("month")

    csv_data = manager.export_csv(month)

    return Response(
        csv_data,
        mimetype="text/csv",
        headers={
            "Content-Disposition":
            f"attachment; filename=expense_report_{month}.csv"
        }
    )


# =========================================================
# RUN
# =========================================================

if __name__ == "__main__":

    app.run(
        debug=True,
        host="127.0.0.1",
        port=5000
    )