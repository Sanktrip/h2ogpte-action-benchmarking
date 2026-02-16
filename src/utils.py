"""
utils.py - Utility functions for the benchmark sample app.

Contains pagination, validation, and data processing helpers.
Several functions have intentional bugs or limitations that serve
as targets for benchmark scenarios.
"""

import re
from typing import Any


# ──────────────────────────────────────────────────────────────
# Pagination
# ──────────────────────────────────────────────────────────────

def paginate_query(items: list, page: int, per_page: int) -> list:
    """Paginate a list of items.

    BUG: Off-by-one error — uses `page * per_page` instead of
    `(page - 1) * per_page`, causing overlap between pages.
    Page 1 returns items 0..per_page-1 correctly, but page 2
    returns items starting at per_page instead of per_page,
    effectively skipping none when page=1 but overlapping for page>=2.

    This bug is the target of PR-01 and ISS-01 scenarios.
    """
    # BUG: should be (page - 1) * per_page
    offset = page * per_page
    return items[offset:offset + per_page]


def get_total_pages(total_items: int, per_page: int) -> int:
    """Calculate total number of pages."""
    if per_page <= 0:
        return 0
    return (total_items + per_page - 1) // per_page


# ──────────────────────────────────────────────────────────────
# Validation
# ──────────────────────────────────────────────────────────────

def validate_email(email: str) -> bool:
    """Validate an email address format."""
    pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    return bool(re.match(pattern, email))


def validate_password(password: str) -> str | None:
    """Validate password strength.

    Returns None if valid, or an error message string if invalid.
    Note: The function signature is misleading — it returns a truthy
    error message on failure, which callers may misinterpret as success.
    """
    if len(password) < 8:
        return "Password must be at least 8 characters"
    return None


# ──────────────────────────────────────────────────────────────
# Search (basic implementation — target of ISS-02)
# ──────────────────────────────────────────────────────────────

def search_items(items: list[dict], query: str, fields: list[str] | None = None) -> list[dict]:
    """Search items by substring match across specified fields.

    Limitations (identified in ISS-02):
    - Only exact substring matching, no fuzzy search
    - No relevance scoring or ranking
    - No support for filters (date, status, category)
    - Linear scan — O(n) per query, slow on large datasets
    """
    if not query:
        return items

    if fields is None:
        fields = ["name", "email"]

    query_lower = query.lower()
    results = []
    for item in items:
        for field in fields:
            value = str(item.get(field, "")).lower()
            if query_lower in value:
                results.append(item)
                break

    return results


# ──────────────────────────────────────────────────────────────
# Data Processing (target of AUTO-02 test generation)
# ──────────────────────────────────────────────────────────────

def parse_csv_row(row: str, delimiter: str = ",") -> list[str]:
    """Parse a single CSV row, handling quoted fields."""
    fields = []
    current = ""
    in_quotes = False

    for char in row:
        if char == '"':
            in_quotes = not in_quotes
        elif char == delimiter and not in_quotes:
            fields.append(current.strip())
            current = ""
        else:
            current += char

    fields.append(current.strip())
    return fields


def validate_csv_headers(headers: list[str], required: list[str]) -> list[str]:
    """Validate CSV headers against required columns.

    Returns list of missing column names (empty if all present).
    """
    header_set = {h.strip().lower() for h in headers}
    missing = [r for r in required if r.lower() not in header_set]
    return missing


def transform_csv_data(
    rows: list[list[str]],
    headers: list[str],
    type_map: dict[str, type] | None = None,
) -> list[dict[str, Any]]:
    """Transform CSV rows into list of dicts with optional type coercion.

    Args:
        rows: List of parsed CSV rows (list of strings).
        headers: Column headers.
        type_map: Optional mapping of column name -> type for coercion.

    Returns:
        List of dicts with header keys and coerced values.

    Raises:
        ValueError: If a value cannot be coerced to the specified type.
    """
    if type_map is None:
        type_map = {}

    result = []
    for row in rows:
        record = {}
        for i, header in enumerate(headers):
            value = row[i] if i < len(row) else ""
            if header in type_map:
                try:
                    value = type_map[header](value)
                except (ValueError, TypeError) as e:
                    raise ValueError(
                        f"Cannot convert '{value}' to {type_map[header].__name__} "
                        f"for column '{header}': {e}"
                    )
            record[header] = value
        result.append(record)
    return result


def filter_records(
    records: list[dict],
    filters: dict[str, Any],
) -> list[dict]:
    """Filter records by exact field matches."""
    result = records
    for key, value in filters.items():
        if value is not None:
            result = [r for r in result if r.get(key) == value]
    return result

def search_users_service(query, filters):
    """Search users by name/email with optional filters."""
    results = db_search_users(query)
    for key, value in filters.items():
        if value:
            results = [u for u in results if u.get(key) == value]
    return results

def db_search_users(query):
    """Database-level user search (substring match)."""
    return db.users.find({"$or": [
        {"name": {"$regex": query, "$options": "i"}},
        {"email": {"$regex": query, "$options": "i"}},
    ]})
