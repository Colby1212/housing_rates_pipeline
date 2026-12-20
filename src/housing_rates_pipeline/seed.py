import tomllib
from pathlib import Path

from housing_rates_pipeline.db import get_connection

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SERIES_FILE = PROJECT_ROOT / "config" / "series.toml"

UPSERT_SERIES = """
    INSERT INTO series (series_id, source, code, frequency, unit, start_date)
    VALUES (%(name)s, %(source)s, %(code)s, %(frequency)s, %(unit)s, %(start_date)s)
    ON CONFLICT (series_id) DO UPDATE SET
        source = EXCLUDED.source,
        code = EXCLUDED.code,
        frequency = EXCLUDED.frequency,
        unit = EXCLUDED.unit,
        start_date = EXCLUDED.start_date
"""


def read_series():
    """Return the list of series defined in config/series.toml."""
    with open(SERIES_FILE, "rb") as f:
        return tomllib.load(f)["series"]


def seed_series():
    """Insert or update every series in the series table."""
    all_series = read_series()
    conn = get_connection()
    try:
        with conn:
            with conn.cursor() as cur:
                cur.executemany(UPSERT_SERIES, all_series)
    finally:
        conn.close()
    return len(all_series)


if __name__ == "__main__":
    print(f"Seeded {seed_series()} series.")