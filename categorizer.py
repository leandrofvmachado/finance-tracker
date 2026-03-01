"""Automatic categorization module for finance transactions."""
import re
from difflib import SequenceMatcher
from typing import Optional, Tuple, List
import sqlite3
from database import get_categorized_transactions


def similarity(a: str, b: str) -> float:
    """Calculate similarity ratio between two strings."""
    return SequenceMatcher(None, a.lower(), b.lower()).ratio()


def normalize_title(title: str) -> str:
    """
    Normalize title for better matching.
    Removes common prefixes and normalizes whitespace.
    """
    # Remove common prefixes
    prefixes = [
        'transferência enviada pelo pix - ',
        'transferência recebida pelo pix - ',
        'compra no débito - ',
        'pagamento de boleto efetuado - ',
    ]

    title_lower = title.lower()
    for prefix in prefixes:
        if title_lower.startswith(prefix):
            title = title[len(prefix):]
            break

    # Extract first meaningful part (before dashes or account numbers)
    # For Pix transfers, get the recipient name
    parts = title.split(' - ')
    if len(parts) > 1:
        # Take the first part which is usually the name/merchant
        title = parts[0].strip()

    # Remove account numbers and masked info
    title = re.sub(r'\d{2,}', '', title)  # Remove sequences of 2+ digits
    title = re.sub(r'\*+', '', title)  # Remove asterisks
    title = re.sub(r'\.{3,}', '', title)  # Remove dots

    return title.strip()


def categorize_transaction(title: str, threshold: float = 0.7) -> Optional[Tuple[str, str]]:
    """
    Find similar transactions and return category/subcategory.

    Args:
        title: Transaction title to categorize
        threshold: Minimum similarity ratio (0-1)

    Returns:
        Tuple of (category, subcategory) or None if no match found
    """
    categorized = get_categorized_transactions()

    if not categorized:
        return None

    normalized_title = normalize_title(title)
    best_match = None
    best_score = 0.0

    for cat_title, category, subcategory in categorized:
        # Try exact match first
        if title.lower() == cat_title.lower():
            return (category, subcategory)

        # Try normalized match
        normalized_cat_title = normalize_title(cat_title)
        if normalized_title == normalized_cat_title:
            return (category, subcategory)

        # Try similarity match
        score = similarity(normalized_title, normalized_cat_title)

        # Also try matching against original title
        score_orig = similarity(title.lower(), cat_title.lower())
        score = max(score, score_orig)

        if score > best_score:
            best_score = score
            best_match = (category, subcategory)

    if best_score >= threshold and best_match:
        return best_match

    return None


def apply_categorization(transactions: List[dict], threshold: float = 0.7) -> List[dict]:
    """
    Apply automatic categorization to a list of transactions.

    Args:
        transactions: List of transaction dictionaries
        threshold: Minimum similarity ratio for matching

    Returns:
        List of transactions with categories applied
    """
    for trans in transactions:
        # Skip if already categorized
        if trans.get('category'):
            continue

        # Try to categorize
        result = categorize_transaction(trans['title'], threshold)
        if result:
            trans['category'] = result[0]
            trans['subcategory'] = result[1]

    return transactions
