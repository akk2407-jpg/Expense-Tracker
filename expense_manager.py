import csv
import io
from datetime import datetime

from database import Database


class ExpenseManager:

    def __init__(self):

        self.db = Database()

    # =====================================================
    # VALIDATE TRANSACTION
    # =====================================================

    def validate_transaction(self, data):

        transaction_type = data.get(
            "transaction_type"
        )

        amount = data.get(
            "amount"
        )

        category = data.get(
            "category"
        )

        transaction_date = data.get(
            "date"
        )

        if transaction_type not in [
            "Expense",
            "Income"
        ]:

            raise ValueError(
                "Transaction type must be Expense or Income."
            )

        try:

            amount = float(amount)

        except (ValueError, TypeError):

            raise ValueError(
                "Amount must be a valid number."
            )

        if amount <= 0:

            raise ValueError(
                "Amount must be greater than 0."
            )

        if not category or not category.strip():

            raise ValueError(
                "Category is required."
            )

        try:

            datetime.strptime(
                transaction_date,
                "%Y-%m-%d"
            )

        except (ValueError, TypeError):

            raise ValueError(
                "Date must be in YYYY-MM-DD format."
            )

        return amount

    # =====================================================
    # ADD
    # =====================================================

    def add_transaction(self, data):

        amount = self.validate_transaction(
            data
        )

        transaction_id = (
            self.db.add_transaction(
                data["transaction_type"],
                amount,
                data["category"].strip(),
                data.get(
                    "description",
                    ""
                ).strip(),
                data["date"]
            )
        )

        return self.db.get_transaction(
            transaction_id
        )

    # =====================================================
    # UPDATE
    # =====================================================

    def update_transaction(
        self,
        transaction_id,
        data
    ):

        amount = self.validate_transaction(
            data
        )

        exists = self.db.update_transaction(
            transaction_id,
            data["transaction_type"],
            amount,
            data["category"].strip(),
            data.get(
                "description",
                ""
            ).strip(),
            data["date"]
        )

        if not exists:

            raise ValueError(
                "Transaction not found."
            )

        return self.db.get_transaction(
            transaction_id
        )

    # =====================================================
    # DELETE
    # =====================================================

    def delete_transaction(
        self,
        transaction_id
    ):

        deleted = self.db.delete_transaction(
            transaction_id
        )

        if not deleted:

            raise ValueError(
                "Transaction not found."
            )

    # =====================================================
    # GET TRANSACTIONS
    # =====================================================

    def get_transactions(
        self,
        month=None
    ):

        return self.db.get_transactions(
            month
        )

    # =====================================================
    # SET BUDGET
    # =====================================================

    def set_budget(
        self,
        month,
        budget
    ):

        if not month:

            raise ValueError(
                "Month is required."
            )

        try:

            datetime.strptime(
                month,
                "%Y-%m"
            )

        except ValueError:

            raise ValueError(
                "Month must be YYYY-MM."
            )

        try:

            budget = float(budget)

        except (ValueError, TypeError):

            raise ValueError(
                "Budget must be a valid number."
            )

        if budget < 0:

            raise ValueError(
                "Budget cannot be negative."
            )

        self.db.set_budget(
            month,
            budget
        )

    # =====================================================
    # DASHBOARD
    # =====================================================

    def get_dashboard(
        self,
        month
    ):

        budget = self.db.get_budget(
            month
        )

        income, expense = (
            self.db.get_monthly_totals(
                month
            )
        )

        remaining = budget - expense

        percentage = 0

        if budget > 0:

            percentage = (
                expense / budget
            ) * 100

        return {

            "month": month,

            "budget": round(
                budget,
                2
            ),

            "income": round(
                income,
                2
            ),

            "expense": round(
                expense,
                2
            ),

            "remaining": round(
                remaining,
                2
            ),

            "percentage": round(
                percentage,
                1
            ),

            "over_budget": remaining < 0
        }

    # =====================================================
    # CATEGORY SUMMARY
    # =====================================================

    def get_category_summary(
        self,
        month
    ):

        return self.db.get_category_summary(
            month
        )

    # =====================================================
    # CSV EXPORT
    # =====================================================

    def export_csv(
        self,
        month
    ):

        transactions = self.get_transactions(
            month
        )

        output = io.StringIO()

        writer = csv.writer(
            output
        )

        writer.writerow([
            "ID",
            "Type",
            "Amount",
            "Category",
            "Description",
            "Date"
        ])

        for transaction in transactions:

            writer.writerow([
                transaction["id"],
                transaction["transaction_type"],
                transaction["amount"],
                transaction["category"],
                transaction["description"],
                transaction["date"]
            ])

        return output.getvalue()