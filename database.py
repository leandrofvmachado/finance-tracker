"""Database operations for finance transaction tracker."""
import sqlite3
import os
from datetime import datetime
from typing import List, Dict, Optional, Tuple
import pandas as pd


DB_PATH = "finance.db"


def init_db():
    """Initialize the database and create tables if they don't exist."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date DATE NOT NULL,
            title TEXT NOT NULL,
            amount REAL NOT NULL,
            category TEXT,
            subcategory TEXT,
            card TEXT,
            identifier TEXT,
            source_file TEXT,
            is_expense INTEGER DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(date, title, amount)
        )
    """)

    # Add is_expense column if it doesn't exist (for existing databases)
    try:
        cursor.execute("ALTER TABLE transactions ADD COLUMN is_expense INTEGER DEFAULT 1")
    except sqlite3.OperationalError:
        pass  # Column already exists

    # Add is_excluded column if it doesn't exist (for existing databases)
    try:
        cursor.execute("ALTER TABLE transactions ADD COLUMN is_excluded INTEGER DEFAULT 0")
    except sqlite3.OperationalError:
        pass  # Column already exists

    # Create index for faster queries
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_date ON transactions(date)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_category ON transactions(category)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_title ON transactions(title)")

    conn.commit()
    conn.close()


def get_connection():
    """Get a database connection."""
    return sqlite3.connect(DB_PATH)


def import_transactions(transactions: List[Dict]) -> Tuple[int, int]:
    """
    Import transactions into the database, skipping duplicates.

    Args:
        transactions: List of transaction dictionaries with keys:
            date, title, amount, category, subcategory, card, identifier, source_file

    Returns:
        Tuple of (imported_count, skipped_count)
    """
    conn = get_connection()
    cursor = conn.cursor()

    imported = 0
    skipped = 0

    for trans in transactions:
        try:
            cursor.execute("""
                INSERT INTO transactions
                (date, title, amount, category, subcategory, card, identifier, source_file, is_expense)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                trans['date'],
                trans['title'],
                trans['amount'],
                trans.get('category'),
                trans.get('subcategory'),
                trans.get('card'),
                trans.get('identifier'),
                trans.get('source_file'),
                trans.get('is_expense', 1)
            ))
            imported += 1
        except sqlite3.IntegrityError:
            # Duplicate transaction
            skipped += 1

    conn.commit()
    conn.close()

    return imported, skipped


def get_transactions(
    months: Optional[List[str]] = None,
    categories: Optional[List[str]] = None,
    subcategories: Optional[List[str]] = None,
    expenses_only: bool = False,
    include_card_payment_month: bool = True,
    payment_type: Optional[str] = None,
    exclude_categories: Optional[List[str]] = None
) -> pd.DataFrame:
    """
    Get transactions with optional filters.

    Args:
        months: List of month strings in format 'YYYY-MM'
        categories: List of category names
        subcategories: List of subcategory names
        expenses_only: Filter only expenses
        include_card_payment_month: If True, include card transactions based on payment month from source_file
        payment_type: Filter by payment type - 'cartão' for card, 'conta' for account, None for all

    Returns:
        DataFrame with transactions
    """
    conn = get_connection()

    query = "SELECT id, date, title, amount, category, subcategory, card, is_expense, is_excluded, source_file FROM transactions WHERE 1=1"
    params = []

    # Always exclude transactions marked as excluded
    query += " AND (is_excluded IS NULL OR is_excluded = 0)"

    if expenses_only:
        query += " AND is_expense = 1"

    # Filter by payment type (cartão or conta)
    if payment_type == 'cartão':
        # Cartão files start with "Nubank_" (may have temp_ prefix)
        # Exclude account files (NU_ but not Nubank_)
        query += " AND ((source_file LIKE 'Nubank_%' OR source_file LIKE 'temp_Nubank_%' OR source_file LIKE '%/Nubank_%') AND source_file NOT LIKE 'temp_NU_%' AND (source_file NOT LIKE 'NU_%' OR source_file LIKE 'Nubank_%'))"
    elif payment_type == 'conta':
        # Conta files start with "NU_" (may have temp_ prefix) but NOT "Nubank"
        query += " AND ((source_file LIKE 'NU_%' AND source_file NOT LIKE 'Nubank_%') OR source_file LIKE 'temp_NU_%')"

    if months:
        month_conditions = []
        for month in months:
            # Regular date filter
            month_conditions.append("date LIKE ?")
            params.append(f"{month}%")

            # If include_card_payment_month is True, also include card transactions
            # where the source_file name contains the month (for card payment files)
            # This handles cases like "Nubank_2026-03-04.csv" or "temp_Nubank_2026-03-04.csv"
            # BUT: only if payment_type is not 'conta' (account), because account files don't use this logic
            if include_card_payment_month and payment_type != 'conta':
                # Match month pattern in filename (YYYY-MM)
                # Only for card files if payment_type is 'cartão' or None
                if payment_type == 'cartão':
                    month_conditions.append("(source_file LIKE 'Nubank_%' AND source_file LIKE ?)")
                else:
                    month_conditions.append("(source_file LIKE 'Nubank_%' AND source_file LIKE ?)")
                params.append(f"%{month}%")

                # Also include card transactions from files that have transactions in this month
                # This handles cases where the file name doesn't match the payment month
                # but contains transactions from that month (e.g., file named for next month's payment)
                if payment_type == 'cartão' or payment_type is None:
                    month_conditions.append("""
                        (source_file LIKE 'Nubank_%' AND source_file IN (
                            SELECT DISTINCT source_file
                            FROM transactions
                            WHERE date LIKE ? AND source_file LIKE 'Nubank_%'
                            GROUP BY source_file
                            HAVING COUNT(*) > 0
                        ))
                    """)
                    params.append(f"{month}%")

        query += " AND (" + " OR ".join(month_conditions) + ")"

    if categories:
        placeholders = ",".join(["?"] * len(categories))
        query += f" AND category IN ({placeholders})"
        params.extend(categories)

    if subcategories:
        placeholders = ",".join(["?"] * len(subcategories))
        query += f" AND subcategory IN ({placeholders})"
        params.extend(subcategories)

    if exclude_categories:
        placeholders = ",".join(["?"] * len(exclude_categories))
        query += f" AND (category IS NULL OR category NOT IN ({placeholders}))"
        params.extend(exclude_categories)

    query += " ORDER BY date DESC, id DESC"

    df = pd.read_sql_query(query, conn, params=params)
    conn.close()

    # Remove source_file from result if it was added
    if 'source_file' in df.columns:
        df = df.drop(columns=['source_file'])

    return df


def update_transaction(
    transaction_id: int,
    title: Optional[str] = None,
    category: Optional[str] = None,
    subcategory: Optional[str] = None,
    card: Optional[str] = None,
    is_expense: Optional[int] = None,
    is_excluded: Optional[int] = None
):
    """Update a transaction's title, category, subcategory, card, is_expense, or is_excluded."""
    conn = get_connection()
    cursor = conn.cursor()

    updates = []
    params = []

    if title is not None:
        updates.append("title = ?")
        params.append(title)

    if category is not None:
        updates.append("category = ?")
        params.append(category)

    if subcategory is not None:
        updates.append("subcategory = ?")
        params.append(subcategory)

    if card is not None:
        updates.append("card = ?")
        params.append(card)

    if is_expense is not None:
        updates.append("is_expense = ?")
        params.append(is_expense)

    if is_excluded is not None:
        updates.append("is_excluded = ?")
        params.append(is_excluded)

    if updates:
        params.append(transaction_id)
        query = f"UPDATE transactions SET {', '.join(updates)} WHERE id = ?"
        cursor.execute(query, params)
        conn.commit()

    conn.close()


def get_categories() -> List[str]:
    """Get distinct categories from the database."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT DISTINCT category FROM transactions WHERE category IS NOT NULL ORDER BY category")
    categories = [row[0] for row in cursor.fetchall()]

    conn.close()
    return categories


def get_subcategories(category: Optional[str] = None) -> List[str]:
    """Get distinct subcategories, optionally filtered by category."""
    conn = get_connection()
    cursor = conn.cursor()

    if category:
        cursor.execute(
            "SELECT DISTINCT subcategory FROM transactions WHERE subcategory IS NOT NULL AND category = ? ORDER BY subcategory",
            (category,)
        )
    else:
        cursor.execute(
            "SELECT DISTINCT subcategory FROM transactions WHERE subcategory IS NOT NULL ORDER BY subcategory"
        )

    subcategories = [row[0] for row in cursor.fetchall()]

    conn.close()
    return subcategories


def get_monthly_summary(
    months: Optional[List[str]] = None,
    categories: Optional[List[str]] = None,
    subcategories: Optional[List[str]] = None,
    payment_type: Optional[str] = None,
    exclude_categories: Optional[List[str]] = None
) -> pd.DataFrame:
    """Get expenses by category per month.
    Includes all expenses, even those without category.
    For simple card files (Nubank_YYYY-MM-DD.csv), uses payment month from source_file.
    For categorized files, uses transaction date.

    Args:
        months: Optional list of month strings in format 'YYYY-MM' to filter
        categories: Optional list of category names to filter
        subcategories: Optional list of subcategory names to filter
        payment_type: Filter by payment type - 'cartão' for card, 'conta' for account, None for all
    """
    conn = get_connection()

    query = """
        WITH file_month_mapping AS (
            -- For each simple card file, check if the month from filename matches transaction dates
            SELECT
                source_file,
                substr(source_file, instr(source_file, 'Nubank_') + 7, 7) as file_month,
                COUNT(DISTINCT strftime('%Y-%m', date)) as distinct_months,
                MIN(strftime('%Y-%m', date)) as min_trans_month,
                MAX(strftime('%Y-%m', date)) as max_trans_month
            FROM transactions
            WHERE source_file LIKE 'Nubank_%-%-%.csv'
              AND source_file NOT LIKE '% - %'
              AND is_expense = 1
              AND (is_excluded IS NULL OR is_excluded = 0)
            GROUP BY source_file
        ),
        transaction_months AS (
            SELECT
                t.id,
                t.date,
                t.amount,
                t.category,
                t.subcategory,
                t.source_file,
                t.is_expense,
                -- Use payment month from filename only if:
                -- 1. It's a simple card file (Nubank_YYYY-MM-DD.csv)
                -- 2. All transactions are in the same month, OR
                -- 3. The file month matches the max transaction month (payment month)
                CASE
                    WHEN t.source_file LIKE 'Nubank_%-%-%.csv'
                         AND t.source_file NOT LIKE '% - %'
                         AND EXISTS (
                             SELECT 1 FROM file_month_mapping fmm
                             WHERE fmm.source_file = t.source_file
                               AND (fmm.distinct_months = 1
                                    OR fmm.file_month = fmm.max_trans_month)
                         ) THEN
                        -- Extract YYYY-MM from simple card filename (e.g., Nubank_2026-02-04.csv -> 2026-02)
                        substr(t.source_file,
                            instr(t.source_file, 'Nubank_') + 7,  -- 7 = length of "Nubank_"
                            7  -- YYYY-MM format
                        )
                    ELSE
                        -- Use transaction date for categorized files, account files, or when filename month doesn't match
                        strftime('%Y-%m', t.date)
                END as month
            FROM transactions t
            WHERE t.is_expense = 1
            AND (t.is_excluded IS NULL OR t.is_excluded = 0)
    """

    params = []

    # Filter by payment type (cartão or conta) - apply in the CTE
    payment_type_filter = ""
    if payment_type == 'cartão':
        # Cartão files start with "Nubank_" (may have temp_ prefix)
        # Exclude account files (NU_ but not Nubank_)
        payment_type_filter = " AND ((t.source_file LIKE 'Nubank_%' OR t.source_file LIKE 'temp_Nubank_%' OR t.source_file LIKE '%/Nubank_%') AND t.source_file NOT LIKE 'temp_NU_%' AND (t.source_file NOT LIKE 'NU_%' OR t.source_file LIKE 'Nubank_%'))"
    elif payment_type == 'conta':
        # Conta files start with "NU_" (may have temp_ prefix) but NOT "Nubank"
        payment_type_filter = " AND ((t.source_file LIKE 'NU_%' AND t.source_file NOT LIKE 'Nubank_%') OR t.source_file LIKE 'temp_NU_%')"

    # Build filter conditions for the CTE
    cte_filters = []
    if payment_type_filter:
        # Remove leading " AND " from payment_type_filter
        payment_filter = payment_type_filter.strip()
        if payment_filter.startswith(" AND "):
            payment_filter = payment_filter[5:]  # Remove " AND "
        cte_filters.append(payment_filter)

    # Add exclude categories filter to CTE (keep transactions without category)
    if exclude_categories:
        placeholders = ",".join(["?"] * len(exclude_categories))
        cte_filters.append(f"(t.category IS NULL OR t.category NOT IN ({placeholders}))")
        params.extend(exclude_categories)

    # Add category filter to CTE
    if categories:
        placeholders = ",".join(["?"] * len(categories))
        cte_filters.append(f"t.category IN ({placeholders})")
        params.extend(categories)

    # Add subcategory filter to CTE
    if subcategories:
        placeholders = ",".join(["?"] * len(subcategories))
        cte_filters.append(f"t.subcategory IN ({placeholders})")
        params.extend(subcategories)

    # Insert all filters into the CTE transaction_months
    if cte_filters:
        filter_clause = " AND " + " AND ".join(cte_filters)
        query = query.replace(
            "FROM transactions t\n            WHERE t.is_expense = 1\n            AND (t.is_excluded IS NULL OR t.is_excluded = 0)",
            f"FROM transactions t\n            WHERE t.is_expense = 1\n            AND (t.is_excluded IS NULL OR t.is_excluded = 0){filter_clause}"
        )

    query += """
        )
        SELECT
            month,
            COALESCE(category, 'Sem categoria') as category,
            SUM(ABS(amount)) as total
        FROM transaction_months
    """

    # Add month filter after calculating month but before grouping
    if months:
        placeholders = ",".join(["?"] * len(months))
        query += f" WHERE month IN ({placeholders})"
        params.extend(months)

    query += """
        GROUP BY month, category
        ORDER BY month DESC, total ASC
    """

    df = pd.read_sql_query(query, conn, params=params)
    conn.close()

    return df


def get_category_totals(payment_type: Optional[str] = None, exclude_categories: Optional[List[str]] = None) -> pd.DataFrame:
    """Get total amounts by category with percentages and counts.

    Args:
        payment_type: Filter by payment type - 'cartão' for card, 'conta' for account, None for all
    """
    conn = get_connection()

    query = """
        SELECT
            category,
            SUM(ABS(amount)) as total,
            COUNT(*) as count
        FROM transactions
        WHERE category IS NOT NULL AND is_expense = 1
        AND (is_excluded IS NULL OR is_excluded = 0)
    """

    # Filter by payment type (cartão or conta)
    if payment_type == 'cartão':
        # Cartão files start with "Nubank_" (may have temp_ prefix)
        # Exclude account files (NU_ but not Nubank_)
        query += " AND ((source_file LIKE 'Nubank_%' OR source_file LIKE 'temp_Nubank_%' OR source_file LIKE '%/Nubank_%') AND source_file NOT LIKE 'temp_NU_%' AND (source_file NOT LIKE 'NU_%' OR source_file LIKE 'Nubank_%'))"
    elif payment_type == 'conta':
        # Conta files start with "NU_" (may have temp_ prefix) but NOT "Nubank"
        query += " AND ((source_file LIKE 'NU_%' AND source_file NOT LIKE 'Nubank_%') OR source_file LIKE 'temp_NU_%')"

    params = []

    # Add exclude categories filter
    if exclude_categories:
        placeholders = ",".join(["?"] * len(exclude_categories))
        query += f" AND category NOT IN ({placeholders})"
        params.extend(exclude_categories)

    query += """
        GROUP BY category
        ORDER BY total ASC
    """

    df = pd.read_sql_query(query, conn, params=params if params else None)

    if not df.empty:
        total_sum = df['total'].sum()
        df['percentage'] = (df['total'] / total_sum * 100).round(2)

    conn.close()

    return df


def get_monthly_total(payment_type: Optional[str] = None) -> float:
    """Get total expenses for the current month.

    Args:
        payment_type: Filter by payment type - 'cartão' for card, 'conta' for account, None for all
    """
    conn = get_connection()
    cursor = conn.cursor()

    current_month = datetime.now().strftime('%Y-%m')
    query = """
        SELECT SUM(ABS(amount))
        FROM transactions
        WHERE date LIKE ? AND is_expense = 1
        AND (is_excluded IS NULL OR is_excluded = 0)
    """

    params = [f"{current_month}%"]

    # Filter by payment type (cartão or conta)
    if payment_type == 'cartão':
        # Cartão files start with "Nubank_" (may have temp_ prefix)
        # Exclude account files (NU_ but not Nubank_)
        query += " AND ((source_file LIKE 'Nubank_%' OR source_file LIKE 'temp_Nubank_%' OR source_file LIKE '%/Nubank_%') AND source_file NOT LIKE 'temp_NU_%' AND (source_file NOT LIKE 'NU_%' OR source_file LIKE 'Nubank_%'))"
    elif payment_type == 'conta':
        # Conta files start with "NU_" (may have temp_ prefix) but NOT "Nubank"
        query += " AND ((source_file LIKE 'NU_%' AND source_file NOT LIKE 'Nubank_%') OR source_file LIKE 'temp_NU_%')"

    cursor.execute(query, params)

    result = cursor.fetchone()[0] or 0.0
    conn.close()

    return result


def get_categorized_transactions() -> List[Tuple[str, str, str]]:
    """
    Get all transactions that have categories for matching purposes.
    Returns list of (title, category, subcategory) tuples.
    """
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT DISTINCT title, category, subcategory
        FROM transactions
        WHERE category IS NOT NULL
    """)

    results = cursor.fetchall()
    conn.close()

    return results
