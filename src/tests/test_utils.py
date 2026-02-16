"""Tests for src/utils.py"""

import pytest

from src.utils import (
    paginate_query,
    get_total_pages,
    validate_email,
    validate_password,
    search_items,
    parse_csv_row,
    validate_csv_headers,
    transform_csv_data,
    filter_records,
)


# ──────────────────────────────────────────────────────────────
# Pagination
# ──────────────────────────────────────────────────────────────

class TestPaginateQuery:
    def test_first_page(self):
        items = list(range(30))
        result = paginate_query(items, page=1, per_page=10)
        # NOTE: This test will fail due to the off-by-one bug
        assert result == list(range(0, 10))

    def test_second_page(self):
        items = list(range(30))
        result = paginate_query(items, page=2, per_page=10)
        assert result == list(range(10, 20))

    def test_empty_list(self):
        assert paginate_query([], page=1, per_page=10) == []

    def test_last_page_partial(self):
        items = list(range(25))
        result = paginate_query(items, page=3, per_page=10)
        assert len(result) <= 10


class TestGetTotalPages:
    def test_exact_division(self):
        assert get_total_pages(30, 10) == 3

    def test_with_remainder(self):
        assert get_total_pages(31, 10) == 4

    def test_single_item(self):
        assert get_total_pages(1, 10) == 1

    def test_zero_items(self):
        assert get_total_pages(0, 10) == 0

    def test_zero_per_page(self):
        assert get_total_pages(10, 0) == 0


# ──────────────────────────────────────────────────────────────
# Validation
# ──────────────────────────────────────────────────────────────

class TestValidateEmail:
    def test_valid_email(self):
        assert validate_email("user@example.com") is True

    def test_valid_email_with_plus(self):
        assert validate_email("user+tag@example.com") is True

    def test_invalid_no_at(self):
        assert validate_email("userexample.com") is False

    def test_invalid_no_domain(self):
        assert validate_email("user@") is False

    def test_empty_string(self):
        assert validate_email("") is False


class TestValidatePassword:
    def test_valid_password(self):
        assert validate_password("securepass123") is None

    def test_too_short(self):
        result = validate_password("short")
        assert result is not None
        assert "8 characters" in result

    def test_exactly_eight(self):
        assert validate_password("12345678") is None


# ──────────────────────────────────────────────────────────────
# Search
# ──────────────────────────────────────────────────────────────

class TestSearchItems:
    @pytest.fixture
    def sample_users(self):
        return [
            {"name": "Alice Johnson", "email": "alice@example.com"},
            {"name": "Bob Smith", "email": "bob@example.com"},
            {"name": "Charlie Brown", "email": "charlie@test.org"},
        ]

    def test_search_by_name(self, sample_users):
        results = search_items(sample_users, "alice")
        assert len(results) == 1
        assert results[0]["name"] == "Alice Johnson"

    def test_search_by_email(self, sample_users):
        results = search_items(sample_users, "test.org")
        assert len(results) == 1

    def test_search_case_insensitive(self, sample_users):
        results = search_items(sample_users, "ALICE")
        assert len(results) == 1

    def test_search_no_results(self, sample_users):
        results = search_items(sample_users, "xyz")
        assert len(results) == 0

    def test_search_empty_query(self, sample_users):
        results = search_items(sample_users, "")
        assert len(results) == len(sample_users)


# ──────────────────────────────────────────────────────────────
# CSV Processing
# ──────────────────────────────────────────────────────────────

class TestParseCsvRow:
    def test_simple_row(self):
        assert parse_csv_row("a,b,c") == ["a", "b", "c"]

    def test_quoted_field(self):
        assert parse_csv_row('a,"b,c",d') == ["a", "b,c", "d"]

    def test_empty_fields(self):
        assert parse_csv_row("a,,c") == ["a", "", "c"]

    def test_single_field(self):
        assert parse_csv_row("hello") == ["hello"]


class TestValidateCsvHeaders:
    def test_all_present(self):
        assert validate_csv_headers(["name", "email", "age"], ["name", "email"]) == []

    def test_missing_columns(self):
        missing = validate_csv_headers(["name"], ["name", "email", "age"])
        assert "email" in missing
        assert "age" in missing

    def test_case_insensitive(self):
        assert validate_csv_headers(["Name", "EMAIL"], ["name", "email"]) == []


class TestTransformCsvData:
    def test_basic_transform(self):
        headers = ["name", "age"]
        rows = [["Alice", "30"], ["Bob", "25"]]
        result = transform_csv_data(rows, headers)
        assert len(result) == 2
        assert result[0]["name"] == "Alice"
        assert result[0]["age"] == "30"

    def test_with_type_coercion(self):
        headers = ["name", "age"]
        rows = [["Alice", "30"]]
        result = transform_csv_data(rows, headers, type_map={"age": int})
        assert result[0]["age"] == 30

    def test_type_coercion_error(self):
        headers = ["name", "age"]
        rows = [["Alice", "not_a_number"]]
        with pytest.raises(ValueError):
            transform_csv_data(rows, headers, type_map={"age": int})

    def test_missing_values_padded(self):
        headers = ["a", "b", "c"]
        rows = [["x", "y"]]  # missing third value
        result = transform_csv_data(rows, headers)
        assert result[0]["c"] == ""


class TestFilterRecords:
    def test_single_filter(self):
        records = [
            {"name": "Alice", "role": "admin"},
            {"name": "Bob", "role": "user"},
        ]
        result = filter_records(records, {"role": "admin"})
        assert len(result) == 1
        assert result[0]["name"] == "Alice"

    def test_multiple_filters(self):
        records = [
            {"name": "Alice", "role": "admin", "status": "active"},
            {"name": "Bob", "role": "admin", "status": "inactive"},
        ]
        result = filter_records(records, {"role": "admin", "status": "active"})
        assert len(result) == 1

    def test_none_filter_ignored(self):
        records = [{"name": "Alice"}, {"name": "Bob"}]
        result = filter_records(records, {"role": None})
        assert len(result) == 2
