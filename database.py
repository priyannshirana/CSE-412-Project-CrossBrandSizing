"""
PostgreSQL connection helpers for Cross-Brand Sizing.

Reads DATABASE_URL from the environment (optionally via a local .env file).
Never hardcode credentials in source code.
"""

from __future__ import annotations

import os
from contextlib import contextmanager
from typing import Iterator

import psycopg
from psycopg.rows import dict_row

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    # python-dotenv is optional; DATABASE_URL can be set in the shell.
    pass


def get_database_url() -> str:
    """Return DATABASE_URL or raise a clear configuration error."""
    url = os.getenv("DATABASE_URL", "").strip()
    if not url:
        raise RuntimeError(
            "DATABASE_URL is not set. Create a .env file from .env.example "
            "or export DATABASE_URL before running database scripts."
        )
    return url


def get_connection(row_factory=dict_row) -> psycopg.Connection:
    """Open a new psycopg connection using DATABASE_URL."""
    return psycopg.connect(get_database_url(), row_factory=row_factory)


@contextmanager
def db_cursor(commit: bool = False) -> Iterator[psycopg.Cursor]:
    """
    Context manager that yields a cursor and closes the connection.

    Set commit=True for INSERT/UPDATE/DELETE operations.
    """
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            yield cur
            if commit:
                conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def check_connection() -> bool:
    """Return True if a simple SELECT 1 against PostgreSQL succeeds."""
    with db_cursor() as cur:
        cur.execute("SELECT 1 AS ok")
        row = cur.fetchone()
        return bool(row and row.get("ok") == 1)
