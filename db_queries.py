"""
Reusable, parameterized PostgreSQL query helpers for Cross-Brand Sizing.

Designed for the Streamlit frontend and AI agent to call without writing raw SQL.
All user-supplied values are passed as parameters (never string-concatenated).
"""

from __future__ import annotations

from typing import Any, Optional

from database import db_cursor

# MeasurementType IDs from data.sql
CHEST_MIN, CHEST_MAX = 1, 2
WAIST_MIN_TOPS, WAIST_MAX_TOPS = 3, 4
WAIST_MIN_BOTTOMS, WAIST_MAX_BOTTOMS = 5, 6


def list_brands() -> list[dict[str, Any]]:
    """Return every brand (id, name, website, fit tendency)."""
    with db_cursor() as cur:
        cur.execute(
            """
            SELECT brand_id, brand_name, website_url, fit_tendency
            FROM Brand
            ORDER BY brand_name
            """
        )
        return list(cur.fetchall())


def list_categories() -> list[dict[str, Any]]:
    """Return every clothing category."""
    with db_cursor() as cur:
        cur.execute(
            """
            SELECT category_id, category_name
            FROM Category
            ORDER BY category_id
            """
        )
        return list(cur.fetchall())


def list_app_users() -> list[dict[str, Any]]:
    """Return AppUser rows including nullable email (no auth logic here)."""
    with db_cursor() as cur:
        cur.execute(
            """
            SELECT user_key, user_name, user_address, email
            FROM AppUser
            ORDER BY user_key
            """
        )
        return list(cur.fetchall())


def get_size_charts(
    brand_name: Optional[str] = None,
    category_name: Optional[str] = None,
    size_label: Optional[str] = None,
    gender_or_fit: Optional[str] = None,
) -> list[dict[str, Any]]:
    """
    Retrieve size charts filtered by brand, category, size label, and/or gender.

    Any filter may be omitted (None). Unrelated filters still require matching rows.
    """
    clauses: list[str] = []
    params: list[Any] = []

    if brand_name is not None:
        clauses.append("LOWER(b.brand_name) = LOWER(%s)")
        params.append(brand_name)
    if category_name is not None:
        clauses.append("LOWER(c.category_name) = LOWER(%s)")
        params.append(category_name)
    if size_label is not None:
        clauses.append("LOWER(sc.size_label) = LOWER(%s)")
        params.append(size_label)
    if gender_or_fit is not None:
        clauses.append("LOWER(sc.gender_or_fit) = LOWER(%s)")
        params.append(gender_or_fit)

    where_sql = ("WHERE " + " AND ".join(clauses)) if clauses else ""

    with db_cursor() as cur:
        cur.execute(
            f"""
            SELECT
                sc.size_chart_id,
                b.brand_name,
                c.category_name,
                sc.gender_or_fit,
                sc.size_system,
                sc.size_label,
                sc.fit_review
            FROM SizeChart sc
            JOIN Brand b ON sc.brand_id = b.brand_id
            JOIN Category c ON sc.category_id = c.category_id
            {where_sql}
            ORDER BY b.brand_name, c.category_name, sc.size_chart_id
            """,
            params,
        )
        return list(cur.fetchall())


def get_full_size_chart(
        brand_name: str,
        category_name: str,
        gender_or_fit: str = "Men",
) -> list[dict[str, Any]]:
    """
    Return the complete size chart for one brand/category/gender,
    including the chest and waist measurement ranges.
    """
    with db_cursor() as cur:
        cur.execute(
            """
            SELECT
                sc.size_chart_id,
                sc.size_label,
                sc.size_system,
                b.brand_name,
                b.fit_tendency,
                c.category_name,
                sc.gender_or_fit,
                MAX(CASE WHEN mt.measurement_type_name = 'Chest (min)' THEN m.value END) AS chest_min,
                MAX(CASE WHEN mt.measurement_type_name = 'Chest (max)' THEN m.value END) AS chest_max,
                MAX(CASE WHEN mt.measurement_type_name = 'Waist (min)' THEN m.value END) AS waist_min,
                MAX(CASE WHEN mt.measurement_type_name = 'Waist (max)' THEN m.value END) AS waist_max,
                MAX(m.unit) as unit,
                FROM SizeChart sc
                JOIN Brand b
                    ON sc.brand_id = b.brand_id
                JOIN Category c 
                    ON sc.category_id = c.category_id
                LEFT JOIN Measurement m
                    ON m.size_chart_id = sc.size_chart_id 
                LEFT JOIN MeasurementType mt
                    ON m.measurement_type_id = mt.measurement_type_id
                WHERE LOWER (b.brand_name) = LOWER(%s)
                    AND LOWER(c.category_name) = LOWER(%s)
                    AND LOWER(sc.gender_or_fit) = LOWER(%s)
                GROUP BY sc.size_chart_id, sc.size_label, sc.size_system, 
                        b.brand_name, b.fit_tendency, c.category_name, sc.gender_or_fit
                ORDER BY sc.size_chart_id
                """,
                (brand_name, category_name, gender_or_fit)
        )

        rows = cur.fetchall()

    results = []

    for row in rows:
        row = dict(row)

        for key in ("chest_min", "chest_max", "waist_min", "waist_max"):
            if row[key] is not None:
                row[key] = float(row[key])

        results.append(row)

    return results    


def get_chest_waist_measurements(
    brand_name: str,
    size_label: str,
    category_name: str,
    gender_or_fit: str = "Men",
) -> Optional[dict[str, Any]]:
    """
    Return chest/waist min-max for one brand size in a category/gender.

    Tops expose chest_min/max and (when present) waist_min/max.
    Bottoms expose waist_min/max only.
    Returns None if no matching size chart exists.
    """
    charts = get_size_charts(
        brand_name=brand_name,
        category_name=category_name,
        size_label=size_label,
        gender_or_fit=gender_or_fit,
    )
    if not charts:
        return None

    chart = charts[0]
    with db_cursor() as cur:
        cur.execute(
            """
            SELECT mt.measurement_type_name, m.value, m.unit
            FROM Measurement m
            JOIN MeasurementType mt
              ON m.measurement_type_id = mt.measurement_type_id
            WHERE m.size_chart_id = %s
            ORDER BY mt.measurement_type_id
            """,
            (chart["size_chart_id"],),
        )
        rows = cur.fetchall()

    result: dict[str, Any] = {
        "brand_name": chart["brand_name"],
        "category_name": chart["category_name"],
        "gender_or_fit": chart["gender_or_fit"],
        "size_system": chart["size_system"],
        "size_label": chart["size_label"],
        "size_chart_id": chart["size_chart_id"],
        "fit_review": chart.get("fit_review"),
        "unit": rows[0]["unit"] if rows else None,
        "chest_min": None,
        "chest_max": None,
        "waist_min": None,
        "waist_max": None,
    }

    for row in rows:
        name = row["measurement_type_name"]
        value = float(row["value"])
        if name == "Chest (min)":
            result["chest_min"] = value
        elif name == "Chest (max)":
            result["chest_max"] = value
        elif name == "Waist (min)":
            result["waist_min"] = value
        elif name == "Waist (max)":
            result["waist_max"] = value

    return result


def compare_measurements_across_brands(
    size_label: str,
    category_name: str,
    gender_or_fit: str = "Men",
) -> list[dict[str, Any]]:
    """
    Compare chest/waist ranges for the same size label across all brands.

    Only charts that share category_name and gender_or_fit are included.
    Alpha and numeric labels are both supported (matched by size_label text).
    """
    with db_cursor() as cur:
        cur.execute(
            """
            SELECT
                b.brand_name,
                c.category_name,
                sc.gender_or_fit,
                sc.size_system,
                sc.size_label,
                MAX(CASE WHEN mt.measurement_type_name = 'Chest (min)' THEN m.value END) AS chest_min,
                MAX(CASE WHEN mt.measurement_type_name = 'Chest (max)' THEN m.value END) AS chest_max,
                MAX(CASE WHEN mt.measurement_type_name = 'Waist (min)' THEN m.value END) AS waist_min,
                MAX(CASE WHEN mt.measurement_type_name = 'Waist (max)' THEN m.value END) AS waist_max
            FROM SizeChart sc
            JOIN Brand b ON sc.brand_id = b.brand_id
            JOIN Category c ON sc.category_id = c.category_id
            JOIN Measurement m ON m.size_chart_id = sc.size_chart_id
            JOIN MeasurementType mt ON m.measurement_type_id = mt.measurement_type_id
            WHERE LOWER(sc.size_label) = LOWER(%s)
              AND LOWER(c.category_name) = LOWER(%s)
              AND LOWER(sc.gender_or_fit) = LOWER(%s)
            GROUP BY
                b.brand_name, c.category_name, sc.gender_or_fit,
                sc.size_system, sc.size_label, sc.size_chart_id
            ORDER BY b.brand_name
            """,
            (size_label, category_name, gender_or_fit),
        )
        rows = cur.fetchall()

    for row in rows:
        for key in ("chest_min", "chest_max", "waist_min", "waist_max"):
            if row.get(key) is not None:
                row[key] = float(row[key])
    return list(rows)


def _primary_midpoint(measurements: dict[str, Any], category_name: str) -> Optional[float]:
    """Pick the comparison midpoint: chest for tops, waist for bottoms."""
    cat = category_name.strip().lower()
    if cat == "tops":
        lo, hi = measurements.get("chest_min"), measurements.get("chest_max")
    elif cat == "bottoms":
        lo, hi = measurements.get("waist_min"), measurements.get("waist_max")
    else:
        return None
    if lo is None or hi is None:
        return None
    return (float(lo) + float(hi)) / 2.0


def convert_size(
    source_brand: str,
    source_size: str,
    target_brand: str,
    category_name: str,
    gender_or_fit: str = "Men",
) -> dict[str, Any]:
    """
    Convert a size from one brand to another using closest matching measurements.

    Rules:
    - Source and target must share the same category and gender.
    - Alpha and numeric size systems are compared via measurement midpoints,
      not by label equality (so H&M Alpha M can map to Levi's Numeric 32, etc.).
    - Unrelated categories/genders are rejected with a clear error payload.
    - Missing charts or measurements return a graceful error payload (no exception).
    """
    result: dict[str, Any] = {
        "ok": False,
        "source_brand": source_brand,
        "source_size": source_size,
        "target_brand": target_brand,
        "category_name": category_name,
        "gender_or_fit": gender_or_fit,
        "recommended_size": None,
        "target_size_system": None,
        "measurement_delta": None,
        "source_measurements": None,
        "target_measurements": None,
        "message": "",
    }

    if source_brand.strip().lower() == target_brand.strip().lower():
        result["message"] = "Source and target brands are the same; no conversion needed."
        result["recommended_size"] = source_size
        result["ok"] = True
        return result

    source = get_chest_waist_measurements(
        source_brand, source_size, category_name, gender_or_fit
    )
    if source is None:
        result["message"] = (
            f"No size chart found for {source_brand} size {source_size} "
            f"in {category_name} / {gender_or_fit}."
        )
        return result

    source_mid = _primary_midpoint(source, category_name)
    if source_mid is None:
        result["message"] = (
            f"Missing primary measurements for {source_brand} {source_size} "
            f"({category_name}). Cannot convert."
        )
        result["source_measurements"] = source
        return result

    target_charts = get_size_charts(
        brand_name=target_brand,
        category_name=category_name,
        gender_or_fit=gender_or_fit,
    )
    if not target_charts:
        result["message"] = (
            f"No {category_name} / {gender_or_fit} size charts found for {target_brand}. "
            "Conversion across unrelated categories or missing brand data is not allowed."
        )
        result["source_measurements"] = source
        return result

    best: Optional[dict[str, Any]] = None
    best_delta = float("inf")

    for chart in target_charts:
        target_meas = get_chest_waist_measurements(
            target_brand,
            chart["size_label"],
            category_name,
            gender_or_fit,
        )
        if target_meas is None:
            continue
        target_mid = _primary_midpoint(target_meas, category_name)
        if target_mid is None:
            continue
        delta = abs(target_mid - source_mid)
        if delta < best_delta:
            best_delta = delta
            best = target_meas

    if best is None:
        result["message"] = (
            f"Could not compare measurements for {target_brand} "
            f"in {category_name} / {gender_or_fit} (missing data)."
        )
        result["source_measurements"] = source
        return result

    result.update(
        {
            "ok": True,
            "recommended_size": best["size_label"],
            "target_size_system": best["size_system"],
            "measurement_delta": round(best_delta, 2),
            "source_measurements": source,
            "target_measurements": best,
            "message": (
                f"{source_brand} {source_size} ({source['size_system']}) ~= "
                f"{target_brand} {best['size_label']} ({best['size_system']}) "
                f"for {category_name} / {gender_or_fit}."
            ),
        }
    )
    return result


def get_brand_fit_tendencies() -> list[dict[str, Any]]:
    """Return each brand's stored fit_tendency."""
    with db_cursor() as cur:
        cur.execute(
            """
            SELECT brand_id, brand_name, fit_tendency, website_url
            FROM Brand
            ORDER BY brand_name
            """
        )
        return list(cur.fetchall())


def get_fit_reviews(
    brand_name: Optional[str] = None,
    category_name: Optional[str] = None,
    limit: int = 50,
) -> list[dict[str, Any]]:
    """Retrieve fit reviews, optionally filtered by brand and/or category."""
    clauses: list[str] = []
    params: list[Any] = []

    if brand_name is not None:
        clauses.append("LOWER(b.brand_name) = LOWER(%s)")
        params.append(brand_name)
    if category_name is not None:
        clauses.append("LOWER(c.category_name) = LOWER(%s)")
        params.append(category_name)

    where_sql = ("WHERE " + " AND ".join(clauses)) if clauses else ""
    params.append(limit)

    with db_cursor() as cur:
        cur.execute(
            f"""
            SELECT
                fr.review_id,
                u.user_name,
                u.email,
                b.brand_name,
                c.category_name,
                fr.size_label,
                fr.gender_or_fit,
                fr.fit_rating,
                fr.review_text,
                fr.created_at
            FROM FitReview fr
            LEFT JOIN AppUser u ON fr.user_key = u.user_key
            JOIN Brand b ON fr.brand_id = b.brand_id
            JOIN Category c ON fr.category_id = c.category_id
            {where_sql}
            ORDER BY fr.created_at DESC
            LIMIT %s
            """,
            params,
        )
        return list(cur.fetchall())


def add_fit_review(
    brand_name: str,
    category_name: str,
    size_label: str,
    fit_rating: str,
    gender_or_fit: str = "Men",
    review_text: Optional[str] = None,
    user_key: Optional[int] = None,
) -> Optional[int]:
    """
    Insert a fit review linked to an existing brand/category (and optional AppUser).

    Returns the new review_id, or None if brand/category cannot be resolved.
    Does not implement authentication — pass user_key from the existing login system.
    """
    with db_cursor(commit=True) as cur:
        cur.execute(
            "SELECT brand_id FROM Brand WHERE LOWER(brand_name) = LOWER(%s)",
            (brand_name,),
        )
        brand = cur.fetchone()
        cur.execute(
            "SELECT category_id FROM Category WHERE LOWER(category_name) = LOWER(%s)",
            (category_name,),
        )
        category = cur.fetchone()
        if not brand or not category:
            return None

        cur.execute(
            """
            INSERT INTO FitReview (
                user_key, brand_id, category_id, size_label,
                gender_or_fit, fit_rating, review_text
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            RETURNING review_id
            """,
            (
                user_key,
                brand["brand_id"],
                category["category_id"],
                size_label,
                gender_or_fit,
                fit_rating,
                review_text,
            ),
        )
        row = cur.fetchone()
        return int(row["review_id"]) if row else None


def save_search_history(
    query_text: str,
    user_key: Optional[int] = None,
    source_brand: Optional[str] = None,
    target_brand: Optional[str] = None,
    category_name: Optional[str] = None,
    size_label: Optional[str] = None,
    gender_or_fit: Optional[str] = None,
    result_summary: Optional[str] = None,
) -> int:
    """
    Save a search / conversion query for a logged-in (or anonymous) user.

    user_key should come from the team's existing AppUser / login system.
    """
    with db_cursor(commit=True) as cur:
        source_id = target_id = category_id = None
        if source_brand:
            cur.execute(
                "SELECT brand_id FROM Brand WHERE LOWER(brand_name) = LOWER(%s)",
                (source_brand,),
            )
            row = cur.fetchone()
            source_id = row["brand_id"] if row else None
        if target_brand:
            cur.execute(
                "SELECT brand_id FROM Brand WHERE LOWER(brand_name) = LOWER(%s)",
                (target_brand,),
            )
            row = cur.fetchone()
            target_id = row["brand_id"] if row else None
        if category_name:
            cur.execute(
                "SELECT category_id FROM Category WHERE LOWER(category_name) = LOWER(%s)",
                (category_name,),
            )
            row = cur.fetchone()
            category_id = row["category_id"] if row else None

        cur.execute(
            """
            INSERT INTO SearchHistory (
                user_key, query_text, source_brand_id, target_brand_id,
                category_id, size_label, gender_or_fit, result_summary
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            RETURNING search_id
            """,
            (
                user_key,
                query_text,
                source_id,
                target_id,
                category_id,
                size_label,
                gender_or_fit,
                result_summary,
            ),
        )
        row = cur.fetchone()
        return int(row["search_id"])


def get_search_history(
    user_key: Optional[int] = None,
    limit: int = 20,
) -> list[dict[str, Any]]:
    """
    Retrieve saved searches. If user_key is provided, filter to that AppUser.

    Compatible with the existing AppUser table used by the login system.
    """
    if user_key is None:
        with db_cursor() as cur:
            cur.execute(
                """
                SELECT
                    sh.search_id,
                    sh.user_key,
                    u.user_name,
                    u.email,
                    sh.query_text,
                    sb.brand_name AS source_brand,
                    tb.brand_name AS target_brand,
                    c.category_name,
                    sh.size_label,
                    sh.gender_or_fit,
                    sh.result_summary,
                    sh.searched_at
                FROM SearchHistory sh
                LEFT JOIN AppUser u ON sh.user_key = u.user_key
                LEFT JOIN Brand sb ON sh.source_brand_id = sb.brand_id
                LEFT JOIN Brand tb ON sh.target_brand_id = tb.brand_id
                LEFT JOIN Category c ON sh.category_id = c.category_id
                ORDER BY sh.searched_at DESC
                LIMIT %s
                """,
                (limit,),
            )
            return list(cur.fetchall())

    with db_cursor() as cur:
        cur.execute(
            """
            SELECT
                sh.search_id,
                sh.user_key,
                u.user_name,
                u.email,
                sh.query_text,
                sb.brand_name AS source_brand,
                tb.brand_name AS target_brand,
                c.category_name,
                sh.size_label,
                sh.gender_or_fit,
                sh.result_summary,
                sh.searched_at
            FROM SearchHistory sh
            LEFT JOIN AppUser u ON sh.user_key = u.user_key
            LEFT JOIN Brand sb ON sh.source_brand_id = sb.brand_id
            LEFT JOIN Brand tb ON sh.target_brand_id = tb.brand_id
            LEFT JOIN Category c ON sh.category_id = c.category_id
            WHERE sh.user_key = %s
            ORDER BY sh.searched_at DESC
            LIMIT %s
            """,
            (user_key, limit),
        )
        return list(cur.fetchall())
