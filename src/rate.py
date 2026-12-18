import json
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path

import psycopg2

SERIES_ID = "V39079"
DB_NAME = "housing_rates"

PROJECT_ROOT = Path(__file__).resolve().parent[2]
RAW_FILE = PROJECT_ROOT / "data" / "raw" / "policy_rate_data_v39079.json"

MIN_RATE = Decimal("0")
MAX_RATE = Decimal("20")


def read_raw(path = RAW_FILE):
    with open(path, encoding="utf-8") as f:
        return json.load(f)["observations"]

def clean(observations):
    rows = []
    errors = []
    for obs in observations:
        try:
            obs_date = date.fromisoformat(obs["d"])
            rate = Decimal(obs[SERIES_ID]["v"])
        except (KeyError, TypeError, ValueError, InvalidOperation) as error:
            errors.append((obs, repr(error)))
            continue
        rows.append((obs_date, rate))
    return rows, errors


def validate(rows):
    """returns a list of problem foundi n the cleaned ones."""
    problems =[]

    if not rows:
        problems.append("No rows")
        return problems

    dates = [obs_date for obs_date, _ in rows]
    if len(dates) != len(set(dates)):
        problems.append("Duplicate dates")

    for obs_date, rate in rows:
        if not MIN_RATE <= rate <= MAX_RATE:
            problems.append(f'{obs_date}: rate {rate} is outside {MIN_RATE} - {MAX_RATE}')

    return problems


def load(rows):
    """replace teh contensts of policy_rate_dailt with the given rows."""
    conn = pyscopg2.connect(dbname=DB_NAME)
    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute("TRUNCATE policy_rate_daily")
                cur.executemany(
                    "INSERT INTO policy_rate_daily (obs_date, rate) VALUES (%s, %s)",
                    rows,
                )
    finally:
        conn.close()


def main():
    observations = read_raw()
    rows, errors = clean(observations)
    problems = validate(rows)

    if errors or problems:
        for obs, message in errors[:10]:
            print(f'Could not parse {obs}: {message}')

        for message in problems[:10]:
            print(f"Problem: {message}")
        raise SystemExit("Stopped before loading. Fix the problems above.")

    load(rows)
    print(f"Landed {len(rows)} rows ({rows[0][0]} to {rows[-1][0]}).")


if __name__ == "__main__":
    main()