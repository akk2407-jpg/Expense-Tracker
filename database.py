import sqlite3
from datetime import datetime


class Database:

    def __init__(self, database="expense_tracker.db"):

        self.database = database

        self.create_tables()

    # =====================================================
    # CONNECTION
    # =====================================================

    def connect(self):

        connection = sqlite3.connect(
            self.database
        )

        connection.row_factory = sqlite3.Row

        return connection

    # =====================================================
    # CREATE TABLES
    # =====================================================

    def create_tables(self):

        connection = self.connect()

        cursor = connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS transactions (

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                transaction_type TEXT NOT NULL,

                amount REAL NOT NULL,

                category TEXT NOT NULL,

                description TEXT,

                date TEXT NOT NULL,

                created_at TEXT NOT NULL
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS monthly_budgets (

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                month TEXT UNIQUE NOT NULL,

                budget REAL NOT NULL
            )
        """)

        connection.commit()

        connection.close()

    # =====================================================
    # ADD TRANSACTION
    # =====================================================

    def add_transaction(
        self,
        transaction_type,
        amount,
        category,
        description,
        transaction_date
    ):

        connection = self.connect()

        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO transactions
            (
                transaction_type,
                amount,
                category,
                description,
                date,
                created_at
            )

            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            transaction_type,
            amount,
            category,
            description,
            transaction_date,
            datetime.now().strftime(
                "%Y-%m-%d %H:%M:%S"
            )
        ))

        transaction_id = cursor.lastrowid

        connection.commit()

        connection.close()

        return transaction_id

    # =====================================================
    # GET TRANSACTIONS
    # =====================================================

    def get_transactions(self, month=None):

        connection = self.connect()

        cursor = connection.cursor()

        if month:

            cursor.execute("""
                SELECT
                    id,
                    transaction_type,
                    amount,
                    category,
                    description,
                    date
                FROM transactions
                WHERE substr(date, 1, 7) = ?
                ORDER BY date DESC, id DESC
            """, (month,))

        else:

            cursor.execute("""
                SELECT
                    id,
                    transaction_type,
                    amount,
                    category,
                    description,
                    date
                FROM transactions
                ORDER BY date DESC, id DESC
            """)

        rows = cursor.fetchall()

        connection.close()

        return [
            dict(row)
            for row in rows
        ]

    # =====================================================
    # GET SINGLE TRANSACTION
    # =====================================================

    def get_transaction(self, transaction_id):

        connection = self.connect()

        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                id,
                transaction_type,
                amount,
                category,
                description,
                date
            FROM transactions
            WHERE id = ?
        """, (transaction_id,))

        row = cursor.fetchone()

        connection.close()

        if row:

            return dict(row)

        return None

    # =====================================================
    # UPDATE TRANSACTION
    # =====================================================

    def update_transaction(
        self,
        transaction_id,
        transaction_type,
        amount,
        category,
        description,
        transaction_date
    ):

        connection = self.connect()

        cursor = connection.cursor()

        cursor.execute("""
            UPDATE transactions

            SET
                transaction_type = ?,
                amount = ?,
                category = ?,
                description = ?,
                date = ?

            WHERE id = ?
        """, (
            transaction_type,
            amount,
            category,
            description,
            transaction_date,
            transaction_id
        ))

        if cursor.rowcount == 0:

            connection.close()

            return False

        connection.commit()

        connection.close()

        return True

    # =====================================================
    # DELETE TRANSACTION
    # =====================================================

    def delete_transaction(self, transaction_id):

        connection = self.connect()

        cursor = connection.cursor()

        cursor.execute("""
            DELETE FROM transactions
            WHERE id = ?
        """, (transaction_id,))

        deleted = cursor.rowcount > 0

        connection.commit()

        connection.close()

        return deleted

    # =====================================================
    # MONTHLY BUDGET
    # =====================================================

    def set_budget(
        self,
        month,
        budget
    ):

        connection = self.connect()

        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO monthly_budgets
            (
                month,
                budget
            )

            VALUES (?, ?)

            ON CONFLICT(month)
            DO UPDATE SET
                budget = excluded.budget
        """, (
            month,
            budget
        ))

        connection.commit()

        connection.close()

    # =====================================================
    # GET BUDGET
    # =====================================================

    def get_budget(self, month):

        connection = self.connect()

        cursor = connection.cursor()

        cursor.execute("""
            SELECT budget
            FROM monthly_budgets
            WHERE month = ?
        """, (month,))

        row = cursor.fetchone()

        connection.close()

        if row:

            return row["budget"]

        return 0

    # =====================================================
    # MONTHLY TOTALS
    # =====================================================

    def get_monthly_totals(self, month):

        connection = self.connect()

        cursor = connection.cursor()

        cursor.execute("""
            SELECT

                COALESCE(
                    SUM(
                        CASE
                            WHEN transaction_type = 'Income'
                            THEN amount
                            ELSE 0
                        END
                    ), 0
                ) AS income,

                COALESCE(
                    SUM(
                        CASE
                            WHEN transaction_type = 'Expense'
                            THEN amount
                            ELSE 0
                        END
                    ), 0
                ) AS expense

            FROM transactions

            WHERE substr(date, 1, 7) = ?
        """, (month,))

        row = cursor.fetchone()

        connection.close()

        return (
            row["income"],
            row["expense"]
        )

    # =====================================================
    # CATEGORY TOTALS
    # =====================================================

    def get_category_summary(self, month):

        connection = self.connect()

        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                category,
                SUM(amount) AS amount

            FROM transactions

            WHERE
                transaction_type = 'Expense'
                AND substr(date, 1, 7) = ?

            GROUP BY category

            ORDER BY amount DESC
        """, (month,))

        rows = cursor.fetchall()

        connection.close()

        return [
            dict(row)
            for row in rows
        ]