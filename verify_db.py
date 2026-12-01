"""
Automated verification for the Cross-Brand Sizing database.

Checks:
1. PostgreSQL connectivity via DATABASE_URL
2. Expected midterm record counts
3. Size chart query helpers
4. Size conversion (including alpha ↔ numeric via measurements)
5. FitReview / SearchHistory tables when present
"""

from __future__ import annotations

import sys
from typing import Callable

from database import check_connection, get_database_url
import db_queries


EXPECTED_COUNTS = {
    "Category": 2,
    "MeasurementType": 6,
    "Brand": 6,
    "SizeChart": 68,
    "Measurement": 172,
    "AppUser": 3,
}


def _pass(name: str, detail: str = "") -> None:
    suffix = f" - {detail}" if detail else ""
    print(f"  PASS: {name}{suffix}")


def _fail(name: str, detail: str) -> None:
    print(f"  FAIL: {name} - {detail}")


def run_checks() -> int:
    print("Cross-Brand Sizing - database verification")
    failures = 0

    try:
        get_database_url()
    except RuntimeError as exc:
        print(f"ERROR: {exc}")
        return 1

    # 1) Connectivity
    print("\n[1] Connectivity")
    try:
        ok = check_connection()
        if ok:
            _pass("SELECT 1")
        else:
            _fail("SELECT 1", "unexpected result")
            failures += 1
    except Exception as exc:
        _fail("connection", str(exc))
        return 1

    # 2) Record counts
    print("\n[2] Expected record counts")
    try:
        from database import db_cursor

        with db_cursor() as cur:
            for table, expected in EXPECTED_COUNTS.items():
                # Unquoted names match schema.sql (PostgreSQL lowercases them).
                allowed = set(EXPECTED_COUNTS)
                assert table in allowed
                cur.execute(f"SELECT COUNT(*) AS n FROM {table}")
                actual = int(cur.fetchone()["n"])
                if actual == expected:
                    _pass(table, f"{actual} rows")
                else:
                    _fail(table, f"got {actual}, expected {expected}")
                    failures += 1
    except Exception as exc:
        _fail("record counts", str(exc))
        failures += 1

    # 3) Size chart / measurement queries
    print("\n[3] Size chart and measurement queries")
    checks: list[tuple[str, Callable[[], None]]] = []

    def check_brands() -> None:
        brands = db_queries.list_brands()
        names = {b["brand_name"] for b in brands}
        assert len(brands) == 6, f"expected 6 brands, got {len(brands)}"
        assert "H&M" in names and "adidas" in names

    def check_categories() -> None:
        cats = db_queries.list_categories()
        names = {c["category_name"] for c in cats}
        assert names == {"Tops", "Bottoms"}

    def check_size_charts() -> None:
        charts = db_queries.get_size_charts(
            brand_name="adidas", category_name="Tops", gender_or_fit="Men"
        )
        assert len(charts) == 6, f"expected 6 adidas tops charts, got {len(charts)}"
        labels = {c["size_label"] for c in charts}
        assert labels == {"XS", "S", "M", "L", "XL", "XXL"}
        assert "fit_review" in charts[0]
        # Existing seed rows keep fit_review NULL for backward compatibility.
        assert all(c.get("fit_review") is None for c in charts)

    def check_measurements() -> None:
        meas = db_queries.get_chest_waist_measurements("H&M", "M", "Tops", "Men")
        assert meas is not None
        assert meas["chest_min"] == 37.0
        assert meas["chest_max"] == 40.3
        assert "fit_review" in meas

    def check_compare() -> None:
        rows = db_queries.compare_measurements_across_brands("M", "Tops", "Men")
        assert len(rows) >= 4
        assert all(r["category_name"] == "Tops" for r in rows)

    def check_app_users_email_column() -> None:
        users = db_queries.list_app_users()
        assert len(users) == 3
        assert all("email" in u for u in users)
        # Seed users intentionally leave email NULL (no unique constraint yet).
        assert all(u.get("email") is None for u in users)

    def check_new_columns_nullable() -> None:
        with db_cursor() as cur:
            cur.execute(
                """
                SELECT column_name, is_nullable, data_type, character_maximum_length
                FROM information_schema.columns
                WHERE table_schema = 'public'
                  AND (
                    (table_name = 'appuser' AND column_name = 'email')
                    OR (table_name = 'sizechart' AND column_name = 'fit_review')
                  )
                ORDER BY table_name, column_name
                """
            )
            cols = {r["column_name"]: r for r in cur.fetchall()}
            assert cols["email"]["is_nullable"] == "YES"
            assert cols["email"]["data_type"] == "character varying"
            assert cols["email"]["character_maximum_length"] == 255
            assert cols["fit_review"]["is_nullable"] == "YES"
            assert cols["fit_review"]["data_type"] == "text"

    for name, fn in [
        ("list_brands", check_brands),
        ("list_categories", check_categories),
        ("get_size_charts (adidas tops)", check_size_charts),
        ("get_chest_waist_measurements (H&M M)", check_measurements),
        ("compare_measurements_across_brands (M tops)", check_compare),
        ("list_app_users email column", check_app_users_email_column),
        ("nullable email + fit_review columns", check_new_columns_nullable),
    ]:
        try:
            fn()
            _pass(name)
        except Exception as exc:
            _fail(name, str(exc))
            failures += 1

    # 4) Size conversion
    print("\n[4] Size conversion")
    try:
        # Alpha -> Alpha (same category/gender)
        conv = db_queries.convert_size("H&M", "M", "UNIQLO", "Tops", "Men")
        assert conv["ok"], conv["message"]
        assert conv["recommended_size"] in {"S", "M", "L", "XL", "XS", "XXL"}
        _pass("H&M M -> UNIQLO tops", conv["message"])

        # Alpha -> Numeric bottoms (measurement-based, not label equality)
        conv2 = db_queries.convert_size("H&M", "M", "Levi's", "Bottoms", "Men")
        assert conv2["ok"], conv2["message"]
        assert conv2["target_size_system"] == "Numeric"
        assert conv2["recommended_size"] is not None
        _pass("H&M M -> Levi's bottoms (alpha->numeric)", conv2["message"])

        # Reject / graceful missing: adidas has no bottoms in seed data
        conv3 = db_queries.convert_size("H&M", "M", "adidas", "Bottoms", "Men")
        assert not conv3["ok"]
        assert "No" in conv3["message"] or "missing" in conv3["message"].lower()
        _pass("graceful missing data (adidas bottoms)", conv3["message"])

        # Unrelated: wrong gender with no women's data
        conv4 = db_queries.convert_size("H&M", "M", "Zara", "Tops", "Women")
        assert not conv4["ok"]
        _pass("reject missing gender data (Women)", conv4["message"])
    except Exception as exc:
        _fail("size conversion", str(exc))
        failures += 1

    # 5) Fit reviews / search history (final tables)
    print("\n[5] FitReview and SearchHistory")
    try:
        tendencies = db_queries.get_brand_fit_tendencies()
        assert any(t["fit_tendency"] == "Runs small" for t in tendencies)
        _pass("get_brand_fit_tendencies")

        reviews = db_queries.get_fit_reviews(limit=10)
        assert isinstance(reviews, list)
        _pass("get_fit_reviews", f"{len(reviews)} row(s)")

        search_id = db_queries.save_search_history(
            query_text="verify_db convert H&M M to UNIQLO Tops",
            user_key=1,
            source_brand="H&M",
            target_brand="UNIQLO",
            category_name="Tops",
            size_label="M",
            gender_or_fit="Men",
            result_summary="verification probe",
        )
        assert isinstance(search_id, int) and search_id > 0
        history = db_queries.get_search_history(user_key=1, limit=5)
        assert any(h["search_id"] == search_id for h in history)
        _pass("save/get_search_history", f"search_id={search_id}")
    except Exception as exc:
        _fail("FitReview/SearchHistory", str(exc))
        failures += 1

    print("\n" + ("All checks passed." if failures == 0 else f"{failures} check(s) failed."))
    return 0 if failures == 0 else 1


if __name__ == "__main__":
    sys.exit(run_checks())
