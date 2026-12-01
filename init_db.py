"""
Initialize PostgreSQL from schema.sql + data.sql, then apply safe migrations.

Safety rules:
- Never DROP tables or truncate a populated database.
- Skip seed import when core tables already contain rows (avoids duplicates).
- Migrations use IF NOT EXISTS / WHERE NOT EXISTS and are always safe to re-run.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

import psycopg

from database import get_connection, get_database_url

ROOT = Path(__file__).resolve().parent
SCHEMA_FILE = ROOT / "schema.sql"
DATA_FILE = ROOT / "data.sql"
MIGRATIONS_DIR = ROOT / "migrations"

CORE_TABLES = (
    "Brand",
    "Category",
    "SizeChart",
    "MeasurementType",
    "Measurement",
    "AppUser",
)

EXPECTED_COUNTS = {
    "Category": 2,
    "MeasurementType": 6,
    "Brand": 6,
    "SizeChart": 68,
    "Measurement": 172,
    "AppUser": 3,
}


def _strip_line_comments(sql: str) -> str:
    """Remove -- line comments outside of strings (simple, seed-file friendly)."""
    out: list[str] = []
    for line in sql.splitlines():
        in_string = False
        buf: list[str] = []
        i = 0
        while i < len(line):
            ch = line[i]
            if ch == "'" and in_string:
                if i + 1 < len(line) and line[i + 1] == "'":
                    buf.append("''")
                    i += 2
                    continue
                in_string = False
                buf.append(ch)
            elif ch == "'" and not in_string:
                in_string = True
                buf.append(ch)
            elif ch == "-" and not in_string and i + 1 < len(line) and line[i + 1] == "-":
                break
            else:
                buf.append(ch)
            i += 1
        out.append("".join(buf))
    return "\n".join(out)


def split_sql_statements(sql: str) -> list[str]:
    """Split a SQL script into statements on semicolons outside quoted strings."""
    sql = _strip_line_comments(sql)
    statements: list[str] = []
    buf: list[str] = []
    in_string = False
    i = 0
    while i < len(sql):
        ch = sql[i]
        if ch == "'" and in_string:
            if i + 1 < len(sql) and sql[i + 1] == "'":
                buf.append("''")
                i += 2
                continue
            in_string = False
            buf.append(ch)
        elif ch == "'" and not in_string:
            in_string = True
            buf.append(ch)
        elif ch == ";" and not in_string:
            stmt = "".join(buf).strip()
            if stmt:
                statements.append(stmt)
            buf = []
        else:
            buf.append(ch)
        i += 1
    tail = "".join(buf).strip()
    if tail:
        statements.append(tail)
    return statements


def execute_sql_script(cur: psycopg.Cursor, sql: str) -> int:
    """Execute each statement in a script. Returns number of statements run."""
    statements = split_sql_statements(sql)
    for stmt in statements:
        cur.execute(stmt)
    return len(statements)


def _strip_select_statements(sql: str) -> str:
    """Remove verification SELECT blocks from data.sql so import only inserts."""
    statements = split_sql_statements(sql)
    inserts = [s for s in statements if not re.match(r"(?is)^SELECT\b", s)]
    return ";\n".join(inserts) + (";" if inserts else "")


def _table_exists(cur: psycopg.Cursor, table_name: str) -> bool:
    cur.execute(
        """
        SELECT EXISTS (
            SELECT 1
            FROM information_schema.tables
            WHERE table_schema = 'public'
              AND LOWER(table_name) = LOWER(%s)
        ) AS present
        """,
        (table_name,),
    )
    row = cur.fetchone()
    return bool(row and row["present"])


def _row_count(cur: psycopg.Cursor, table_name: str) -> int:
    # Table names come from our fixed CORE_TABLES / expected set only.
    # Do not quote mixed-case names: PostgreSQL folds unquoted identifiers to lowercase,
    # matching how schema.sql creates Brand, Category, etc.
    allowed = set(CORE_TABLES) | {"FitReview", "SearchHistory"}
    if table_name not in allowed:
        raise ValueError(f"Refusing to count unknown table: {table_name}")
    cur.execute(f"SELECT COUNT(*) AS n FROM {table_name}")
    row = cur.fetchone()
    return int(row["n"])


def _core_tables_populated(cur: psycopg.Cursor) -> bool:
    """True if any core midterm table already has rows."""
    for table in CORE_TABLES:
        if _table_exists(cur, table) and _row_count(cur, table) > 0:
            return True
    return False


def _all_core_tables_exist(cur: psycopg.Cursor) -> bool:
    return all(_table_exists(cur, t) for t in CORE_TABLES)


def apply_schema(cur: psycopg.Cursor) -> None:
    sql = SCHEMA_FILE.read_text(encoding="utf-8")
    n = execute_sql_script(cur, sql)
    print(f"  schema.sql: executed {n} statements")


def apply_data(cur: psycopg.Cursor) -> None:
    raw = DATA_FILE.read_text(encoding="utf-8")
    sql = _strip_select_statements(raw)
    if not sql.strip():
        raise RuntimeError("data.sql contained no INSERT statements after cleanup.")
    n = execute_sql_script(cur, sql)
    print(f"  data.sql: executed {n} statements (SELECTs stripped)")


def apply_migrations(cur: psycopg.Cursor) -> list[str]:
    applied: list[str] = []
    if not MIGRATIONS_DIR.is_dir():
        return applied
    for path in sorted(MIGRATIONS_DIR.glob("*.sql")):
        sql = path.read_text(encoding="utf-8")
        n = execute_sql_script(cur, sql)
        applied.append(f"{path.name} ({n} statements)")
    return applied


def main() -> int:
    print("Cross-Brand Sizing - database initialization")
    try:
        get_database_url()
    except RuntimeError as exc:
        print(f"ERROR: {exc}")
        return 1

    if not SCHEMA_FILE.is_file() or not DATA_FILE.is_file():
        print("ERROR: schema.sql and data.sql must exist next to init_db.py")
        return 1

    conn = get_connection()
    try:
        with conn.cursor() as cur:
            populated = _core_tables_populated(cur)
            tables_ready = _all_core_tables_exist(cur)

            if populated:
                print(
                    "Core tables already contain data. "
                    "Skipping schema.sql / data.sql to avoid duplicates or overwrites."
                )
                for table in CORE_TABLES:
                    if _table_exists(cur, table):
                        print(f"  {table}: {_row_count(cur, table)} rows")
            elif tables_ready:
                print("Core tables exist but are empty. Importing data.sql only...")
                apply_data(cur)
                print("Seed data imported.")
            else:
                print("Empty / incomplete database detected. Applying schema.sql + data.sql...")
                apply_schema(cur)
                apply_data(cur)
                print("Schema and seed data imported.")

            print("Applying safe migrations...")
            applied = apply_migrations(cur)
            if applied:
                for name in applied:
                    print(f"  applied {name}")
            else:
                print("  (no migration files found)")

        conn.commit()
    except Exception as exc:
        conn.rollback()
        print(f"ERROR during initialization: {exc}")
        return 1
    finally:
        conn.close()

    conn = get_connection()
    try:
        with conn.cursor() as cur:
            print("\nRow counts after init:")
            mismatches = []
            for table, expected in EXPECTED_COUNTS.items():
                if not _table_exists(cur, table):
                    mismatches.append(f"{table} missing")
                    continue
                actual = _row_count(cur, table)
                status = "OK" if actual == expected else f"EXPECTED {expected}"
                if actual != expected:
                    mismatches.append(f"{table}: got {actual}, expected {expected}")
                print(f"  {table}: {actual} ({status})")

            for extra in ("FitReview", "SearchHistory"):
                if _table_exists(cur, extra):
                    print(f"  {extra}: {_row_count(cur, extra)} rows")

            if mismatches:
                print("\nWARNING: some expected counts did not match:")
                for item in mismatches:
                    print(f"  - {item}")
                print(
                    "If you skipped import because the DB was already populated, "
                    "this may be intentional."
                )
            else:
                print("\nInitialization complete.")
    finally:
        conn.close()

    return 0


if __name__ == "__main__":
    sys.exit(main())
