import logging

from psycopg2.extras import execute_values

from housing_rates_pipeline.db import get_connection

logger = logging.getLogger(__name__)

UPSERT_OBSERVATIONS = """
    INSERT INTO raw_observations (series_id, obs_date, value)
    VALUES %s
    ON CONFLICT (series_id, obs_date) DO UPDATE SET
        value = EXCLUDED.value,
        fetched_at = now()
    WHERE raw_observations.value IS DISTINCT FROM EXCLUDED.value
"""


def upsert_observations(series_id, rows):
    """Insert or update (date, value) pairs for one series."""
    if not rows:
        logger.warning("No rows to load for %s", series_id)
        return 0
    data = [(series_id, obs_date, value) for obs_date, value in rows]
    conn = get_connection()
    try:
        with conn:
            with conn.cursor() as cur:
                execute_values(cur, UPSERT_OBSERVATIONS, data, page_size=1000)
    finally:
        conn.close()
    logger.info("Loaded %s rows for %s", len(data), series_id)
    return len(data)


if __name__ == "__main__":
    # Temporary test run until pipeline.py exists (Day 6)
    from housing_rates_pipeline.extract.boc import fetch_series

    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    rows = fetch_series("V80691335", "2008-01-01")
    upsert_observations("mortgage_rate_5y", rows)