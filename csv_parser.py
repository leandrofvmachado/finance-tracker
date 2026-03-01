"""CSV parsing module for finance transaction tracker."""
import csv
import os
from datetime import datetime
from typing import List, Dict, Optional
import re


def parse_date(date_str: str) -> str:
    """
    Parse date string and normalize to YYYY-MM-DD format.
    Handles DD/MM/YYYY and YYYY-MM-DD formats.
    """
    if not date_str or date_str.strip() == '':
        return None

    date_str = date_str.strip()

    # Try YYYY-MM-DD format first
    try:
        dt = datetime.strptime(date_str, '%Y-%m-%d')
        return dt.strftime('%Y-%m-%d')
    except ValueError:
        pass

    # Try DD/MM/YYYY format
    try:
        dt = datetime.strptime(date_str, '%d/%m/%Y')
        return dt.strftime('%Y-%m-%d')
    except ValueError:
        pass

    # Try DD/MM/YY format (2-digit year)
    try:
        dt = datetime.strptime(date_str, '%d/%m/%y')
        return dt.strftime('%Y-%m-%d')
    except ValueError:
        pass

    return None


def parse_amount(amount_str: str) -> Optional[float]:
    """
    Parse amount string and convert to float.
    Handles Brazilian format (comma as decimal separator) and quotes.
    """
    if not amount_str or amount_str.strip() == '':
        return None

    # Remove quotes and whitespace
    amount_str = amount_str.strip().strip('"').strip("'")

    # Replace comma with dot for Brazilian format
    amount_str = amount_str.replace(',', '.')

    # Remove any currency symbols or spaces
    amount_str = re.sub(r'[^\d.-]', '', amount_str)

    try:
        return float(amount_str)
    except ValueError:
        return None


def detect_csv_format(file_path: str) -> str:
    """
    Detect CSV format by reading headers.
    Returns: 'simple', 'nu', or 'categorized'
    """
    with open(file_path, 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        headers = [h.strip().lower() for h in next(reader)]

    # Check for NU format
    if 'data' in headers and 'valor' in headers and 'identificador' in headers and 'descrição' in headers:
        return 'nu'

    # Check for categorized format
    if 'categoria 1' in headers or 'categoria' in headers:
        return 'categorized'

    # Default to simple format
    return 'simple'


def parse_simple_format(file_path: str, payment_month: Optional[str] = None) -> List[Dict]:
    """
    Parse simple CSV format: date,title,amount

    Args:
        file_path: Path to CSV file
        payment_month: Optional payment month in format 'YYYY-MM' to rename source_file
    """
    transactions = []
    filename = os.path.basename(file_path)

    # If payment_month is provided, rename the file to include payment month
    if payment_month:
        # Extract base name without extension
        base_name = os.path.splitext(filename)[0]
        # Remove 'temp_' prefix if present
        if base_name.startswith('temp_'):
            base_name = base_name[5:]
        # Create new filename with payment month
        filename = f"Nubank_{payment_month}-01.csv"

    with open(file_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            date = parse_date(row.get('date', ''))
            title = row.get('title', '').strip()
            amount = parse_amount(row.get('amount', ''))

            if date and title and amount is not None:
                # Card transactions: positive values are expenses
                # Check if it's income (like "Pagamento recebido")
                is_expense = 1
                title_lower = title.lower()
                income_keywords = ['pagamento recebido', 'transferência recebida', 'recebido']
                if any(keyword in title_lower for keyword in income_keywords):
                    # Any transaction with income keywords should be marked as income
                    is_expense = 0
                elif amount < 0:
                    # Negative amount in card format might be refund/credit
                    is_expense = 0

                transactions.append({
                    'date': date,
                    'title': title,
                    'amount': abs(amount),  # Always store as positive
                    'category': None,
                    'subcategory': None,
                    'card': None,
                    'identifier': None,
                    'source_file': filename,
                    'is_expense': is_expense
                })

    return transactions


def parse_nu_format(file_path: str) -> List[Dict]:
    """Parse NU format: Data,Valor,Identificador,Descrição"""
    transactions = []
    filename = os.path.basename(file_path)

    with open(file_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            date = parse_date(row.get('Data', ''))
            amount = parse_amount(row.get('Valor', ''))
            identifier = row.get('Identificador', '').strip()
            description = row.get('Descrição', '').strip()

            # Skip transactions with "Pagamento de fatura" in description
            if description and 'Pagamento de fatura' in description:
                continue

            if date and description and amount is not None:
                # In NU format: negative values are expenses, positive are income
                # Invert sign: expenses (negative) become positive, income (positive) stays positive
                # But mark income as is_expense=0
                is_expense = 1 if amount < 0 else 0

                # For expenses (negative), invert to positive for consistency
                # For income (positive), keep as positive but mark as not expense
                if amount < 0:
                    amount = abs(amount)  # Invert negative to positive

                transactions.append({
                    'date': date,
                    'title': description,
                    'amount': amount,
                    'category': None,
                    'subcategory': None,
                    'card': None,
                    'identifier': identifier,
                    'source_file': filename,
                    'is_expense': is_expense
                })

    return transactions


def parse_categorized_format(file_path: str) -> List[Dict]:
    """Parse categorized CSV format: date,title,amount,Categoria 1,Sub categoria,,Cartão,,"""
    transactions = []
    filename = os.path.basename(file_path)

    with open(file_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            # Try different possible column names
            date = parse_date(row.get('date', '') or row.get('Date', ''))
            title = (row.get('title', '') or row.get('Title', '')).strip()
            amount = parse_amount(row.get('amount', '') or row.get('Amount', ''))

            # Handle category columns
            category = (row.get('Categoria 1', '') or row.get('Categoria', '') or row.get('category', '')).strip()
            category = category if category else None

            subcategory = (row.get('Sub categoria', '') or row.get('Subcategory', '') or row.get('subcategory', '')).strip()
            subcategory = subcategory if subcategory else None

            card = (row.get('Cartão', '') or row.get('Card', '') or row.get('card', '')).strip()
            card = card if card else None

            if date and title and amount is not None:
                # Check if it's income based on title or amount
                is_expense = 1
                title_lower = title.lower()
                income_keywords = ['pagamento recebido', 'transferência recebida', 'recebido']
                if any(keyword in title_lower for keyword in income_keywords):
                    is_expense = 0
                elif amount < 0:
                    # Negative amount might be refund/credit
                    is_expense = 0

                transactions.append({
                    'date': date,
                    'title': title,
                    'amount': abs(amount),  # Always store as positive
                    'category': category,
                    'subcategory': subcategory,
                    'card': card,
                    'identifier': None,
                    'source_file': filename,
                    'is_expense': is_expense
                })

    return transactions


def parse_csv_file(file_path: str, payment_month: Optional[str] = None) -> List[Dict]:
    """
    Parse a CSV file and return list of transaction dictionaries.
    Automatically detects the format.

    Args:
        file_path: Path to CSV file
        payment_month: Optional payment month in format 'YYYY-MM' for card files
    """
    if not os.path.exists(file_path):
        return []

    format_type = detect_csv_format(file_path)

    if format_type == 'nu':
        return parse_nu_format(file_path)
    elif format_type == 'categorized':
        return parse_categorized_format(file_path)
    else:
        return parse_simple_format(file_path, payment_month)


def scan_csv_folder(folder_path: str = '.') -> List[str]:
    """
    Scan folder for CSV files.
    Returns list of CSV file paths.
    """
    csv_files = []

    if not os.path.exists(folder_path):
        return csv_files

    for filename in os.listdir(folder_path):
        if filename.lower().endswith('.csv'):
            file_path = os.path.join(folder_path, filename)
            csv_files.append(file_path)

    return csv_files
