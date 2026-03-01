# Finance Transaction Tracker

A simple Streamlit-based application to track and categorize financial transactions from CSV files.

## Features

- Import transactions from multiple CSV formats (Nubank card, NU account, categorized)
- Automatic categorization based on similar transaction titles
- Filter transactions by month, category, and subcategory
- Editable transaction table (spreadsheet-like interface)
- Visual charts: expenses by category per month, category distribution
- Summary tables: category totals with percentages and counts
- Monthly total summary

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

1. Start the Streamlit app:
```bash
streamlit run app.py
```

2. Import CSV files:
   - Use the sidebar to upload CSV files, or
   - Click "Scan Folder & Import New Transactions" to import all CSV files in the current directory

3. The app will automatically:
   - Detect duplicate transactions (skips them)
   - Categorize new transactions based on similar existing transactions
   - Update the database with new transactions

4. Use filters in the sidebar to view specific transactions

5. Edit transactions directly in the table and click "Save Changes"

## CSV Formats Supported

1. **Simple Format** (`Nubank_2026-01-04.csv`):
   - Columns: `date,title,amount`
   - Date format: YYYY-MM-DD
   - Amount: decimal with dot

2. **NU Format** (`NU_69967296_*.csv`):
   - Columns: `Data,Valor,Identificador,Descrição`
   - Date format: DD/MM/YYYY
   - Amount: decimal with dot

3. **Categorized Format** (`Nubank_2026-01-04 - Nubank_2026-01-04.csv`):
   - Columns: `date,title,amount,Categoria 1,Sub categoria,,Cartão,,`
   - Date format: DD/MM/YYYY or YYYY-MM-DD
   - Amount: decimal with comma (Brazilian format)

## Database

The application uses SQLite (`finance.db`) to store transactions. The database is created automatically on first run.

## Categorization

The app uses fuzzy string matching to automatically categorize new transactions based on existing categorized transactions. Transactions with similar titles will receive the same category and subcategory.
