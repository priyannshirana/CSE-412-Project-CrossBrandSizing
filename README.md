 # CSE 412 — Cross-Brand Sizing

Python + PostgreSQL project that compares clothing sizes across brands using official size-chart measurements.

**Database owner notes:** this repository keeps the midterm SQL files (`schema.sql`, `data.sql`, `queries.sql`, `demo.sql`) and adds a Python database layer for the final Streamlit / AI-agent application. Frontend, login, and the LLM agent are owned by teammates — this README documents how they connect to PostgreSQL through the shared query helpers.

---

## What’s in the database

### Midterm tables (unchanged seed data)

| Table | Purpose | Seed rows |
|-------|---------|-----------|
| `Brand` | Clothing brands + fit tendency | 6 |
| `Category` | Tops / Bottoms | 2 |
| `SizeChart` | Brand + category + gender + size label (+ nullable `fit_review`) | 68 |
| `MeasurementType` | Chest/Waist min/max | 6 |
| `Measurement` | Numeric values (inches) | 172 |
| `AppUser` | Placeholder users for login integration (+ nullable `email`) | 3 |

### Final-app tables / additive migrations

| Table | Purpose |
|-------|---------|
| `FitReview` | User fit feedback linked to `AppUser` + `Brand` |
| `SearchHistory` | Saved queries / conversions linked to `AppUser` |

Migration files:

- `migrations/001_add_fit_review_and_search_history.sql` — creates `FitReview` / `SearchHistory`
- `migrations/002_add_appuser_email_and_sizechart_fit_review.sql` — adds nullable `AppUser.email` and `SizeChart.fit_review`

They use `IF NOT EXISTS` / `ADD COLUMN IF NOT EXISTS` and do **not** delete or replace midterm data. Seed rows leave `email` and `fit_review` as `NULL` for backward compatibility. A `UNIQUE` constraint on email is intentionally deferred until account requirements are finalized.

`AppUser` remains the shared login table (`user_key`, `user_name`, `user_address`, `email`). Do **not** add a second authentication schema here — the login teammate should use `AppUser` and pass `user_key` into `save_search_history` / `add_fit_review`.

Note: `SizeChart.fit_review` is optional free-text notes on a size chart row. The separate `FitReview` table stores user-submitted fit feedback.

---

## Secure database configuration

1. Create a PostgreSQL database (local install, Docker, or a hosted provider).
2. Copy the example env file:

```bash
cp .env.example .env
```

3. Edit `.env` and set **one** connection URL (never commit this file):

```env
DATABASE_URL=postgresql://USERNAME:PASSWORD@HOST:PORT/DATABASE_NAME
```

**What you need to provide:**

| Piece | Example | Notes |
|-------|---------|--------|
| Username | `sizing` | DB role with rights to create tables / insert |
| Password | *(your secret)* | Keep only in `.env` or your shell |
| Host | `localhost` or cloud hostname | |
| Port | `5432` (default) | |
| Database name | `cross_brand_sizing` | Empty database preferred for first import |

Optional local Docker database:

```bash
docker run --name cross-brand-pg -e POSTGRES_USER=sizing -e POSTGRES_PASSWORD=sizing -e POSTGRES_DB=cross_brand_sizing -p 5432:5432 -d postgres:16
```

Then in `.env`:

```env
DATABASE_URL=postgresql://sizing:sizing@localhost:5432/cross_brand_sizing
```

---

## Python setup

```bash
python -m venv .venv

# Windows PowerShell
.\.venv\Scripts\Activate.ps1

# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
```

---

## Import data (safe init)

```bash
python init_db.py
```

Behavior:

- If the six midterm tables are **missing/empty** → runs `schema.sql` then `data.sql` (verification `SELECT`s at the end of `data.sql` are skipped).
- If any midterm table **already has rows** → **skips** schema/data import so existing data is not duplicated or overwritten.
- Always applies safe migrations under `migrations/`.

Ask a teammate before forcing a reload of a shared nonempty database.

---

## Verify the database

```bash
python verify_db.py
```

This checks connectivity, expected row counts, size-chart helpers, size conversion (including alpha ↔ numeric), and FitReview / SearchHistory helpers.

---

## Run the Streamlit app

Once the frontend teammate’s entry file is present (for example `app.py` or `streamlit_app.py`):

```bash
streamlit run app.py
```

The app should read `DATABASE_URL` the same way `database.py` does (via `.env` / environment variables). Do not hardcode credentials in Streamlit code.

---

## Troubleshooting

### `ImportError: cannot import name 'genai' from 'google' (unknown location)`

The `google-genai` package is missing from the Python environment Streamlit is running in. Common causes:

- `requirements.txt` was not re-installed after pulling (the Gemini agent added `google-genai`).
- The wrong package was installed. `google` and `google-generativeai` do **not** provide `from google import genai`.
- `pip` and `streamlit` point at different Python installs (common on Windows, or when the venv is not activated).

Fix, from the project folder with the venv activated:

```bash
python -m pip uninstall -y google google-generativeai
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Using `python -m` for both commands makes sure they use the same Python.

If it still fails, check which Python is running and whether it can see the package:

```bash
python -c "import sys; print(sys.executable); from google import genai; print(genai.__file__)"
```

If that command succeeds but the app still errors, Streamlit is running under a different Python. Start it with `python -m streamlit run app.py`.

---

## Using query helpers from the AI agent / frontend

Import from `db_queries` (which uses `database.py` under the hood):

```python
from db_queries import (
    list_brands,
    list_categories,
    list_app_users,
    get_size_charts,
    get_chest_waist_measurements,
    compare_measurements_across_brands,
    convert_size,
    get_brand_fit_tendencies,
    get_fit_reviews,
    add_fit_review,
    save_search_history,
    get_search_history,
)

# Examples
brands = list_brands()
charts = get_size_charts(brand_name="adidas", category_name="Tops", gender_or_fit="Men")
meas = get_chest_waist_measurements("H&M", "M", "Tops", "Men")
compare = compare_measurements_across_brands("M", "Tops", "Men")

# Closest measurement match; works across Alpha and Numeric size systems
result = convert_size("H&M", "M", "Levi's", "Bottoms", "Men")
# result["ok"], result["recommended_size"], result["message"]

# Login teammate passes AppUser.user_key when available
save_search_history(
    query_text="Convert H&M M bottoms to Levi's",
    user_key=1,
    source_brand="H&M",
    target_brand="Levi's",
    category_name="Bottoms",
    size_label="M",
    gender_or_fit="Men",
    result_summary=result["message"],
)
```

**Size-conversion rules encoded in `convert_size`:**

- Same category and gender only (tops ≠ bottoms; missing women’s charts fail gracefully).
- Comparison uses chest midpoint for Tops and waist midpoint for Bottoms.
- Labels are not assumed equal across brands; Alpha and Numeric systems match via measurements.

---

## Generating a real PostgreSQL dump (`pg_dump`)

`schema.sql` / `data.sql` are **seed scripts**, not database dumps. For the final rubric, create a dump from a live PostgreSQL instance with `pg_dump`.

### Custom-format dump (recommended)

```bash
# Windows (PowerShell) — create a backups folder first
mkdir backups -Force

pg_dump --dbname="$env:DATABASE_URL" --format=custom --file=backups/cross_brand_sizing.dump
```

```bash
# macOS / Linux
mkdir -p backups
pg_dump "$DATABASE_URL" --format=custom --file=backups/cross_brand_sizing.dump
```

### Plain SQL dump (human-readable)

```bash
pg_dump "$DATABASE_URL" --format=plain --file=backups/cross_brand_sizing.sql
```

### Restore

```bash
# custom format
pg_restore --dbname="$DATABASE_URL" --clean --if-exists backups/cross_brand_sizing.dump

# plain SQL
psql "$DATABASE_URL" -f backups/cross_brand_sizing.sql
```

Do **not** commit dump files that contain production credentials or private user data. `.gitignore` already excludes `*.dump` and `backups/`.

---

## Midterm SQL files (still used)

| File | Role |
|------|------|
| `schema.sql` | Creates the six midterm tables |
| `data.sql` | Inserts preserved seed data |
| `queries.sql` | Sample ad-hoc SQL from Phase 2 |
| `demo.sql` | Interactive `psql` demo (`\i demo.sql`) |

---

## Project layout (database deliverables)

```
schema.sql / data.sql / queries.sql / demo.sql
migrations/001_add_fit_review_and_search_history.sql
migrations/002_add_appuser_email_and_sizechart_fit_review.sql
database.py          # DATABASE_URL + psycopg connection helpers
db_queries.py        # parameterized query / conversion API
init_db.py           # safe import + migrations
verify_db.py         # automated checks
database_dump.sql    # real pg_dump of the populated database
requirements.txt
.env.example
README.md
```
