import sqlite3
from datetime import datetime
from fastmcp import FastMCP

mcp = FastMCP("Expense Tracker")

DB_FILE = "expenses.db"


def init_db():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            description TEXT,
            date TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


init_db()


@mcp.tool()
def add_expense(
    amount: float,
    category: str,
    description: str = "",
    date: str = None
) -> str:
    """
    Add a new expense.
    """

    if date is None:
        date = datetime.now().strftime("%Y-%m-%d")

    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO expenses
        (amount, category, description, date)
        VALUES (?, ?, ?, ?)
        """,
        (amount, category, description, date),
    )

    expense_id = cursor.lastrowid

    conn.commit()
    conn.close()

    return f"Expense added successfully. ID={expense_id}"


@mcp.tool()
def list_expenses(limit: int = 50):
    """
    List recent expenses.
    """

    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT *
        FROM expenses
        ORDER BY date DESC, id DESC
        LIMIT ?
        """,
        (limit,),
    )

    rows = cursor.fetchall()
    conn.close()

    return [dict(row) for row in rows]


@mcp.tool()
def get_summary(
    start_date: str = None,
    end_date: str = None,
):
    """
    Get expense summary.
    """

    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    query = """
        SELECT
            category,
            SUM(amount)
        FROM expenses
    """

    params = []

    if start_date and end_date:
        query += " WHERE date BETWEEN ? AND ?"
        params.extend([start_date, end_date])

    query += " GROUP BY category"

    cursor.execute(query, params)

    results = cursor.fetchall()

    total_query = "SELECT SUM(amount) FROM expenses"

    if start_date and end_date:
        total_query += " WHERE date BETWEEN ? AND ?"
        cursor.execute(total_query, [start_date, end_date])
    else:
        cursor.execute(total_query)

    total = cursor.fetchone()[0] or 0

    conn.close()

    return {
        "total_expense": round(total, 2),
        "by_category": {
            category: round(amount, 2)
            for category, amount in results
        },
    }


@mcp.tool()
def delete_expense(expense_id: int):
    """
    Delete expense by ID.
    """

    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM expenses WHERE id = ?",
        (expense_id,),
    )

    affected = cursor.rowcount

    conn.commit()
    conn.close()

    if affected == 0:
        return "Expense not found"

    return "Expense deleted"


@mcp.tool()
def export_csv():
    """
    Export all expenses as CSV text.
    """

    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, amount, category, description, date
        FROM expenses
        ORDER BY date DESC
    """)

    rows = cursor.fetchall()
    conn.close()

    csv_lines = [
        "id,amount,category,description,date"
    ]

    for row in rows:
        csv_lines.append(
            f"{row[0]},{row[1]},{row[2]},\"{row[3]}\",{row[4]}"
        )

    return "\n".join(csv_lines)


if __name__ == "__main__":
    mcp.run(transport="stdio")