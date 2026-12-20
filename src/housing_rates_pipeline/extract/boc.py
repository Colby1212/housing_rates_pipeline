import logging
from datetime import date
from decimal import Decimal
from pathlib import Path

import requests

logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).resolve().parents[3]
RAW_DIR = PROJECT_ROOT / "data" / "raw" / "boc"
BASE_URL = "https://www.bankofcanada.ca/valet/observations"


def fetch_series(code, start_date):
    """Download one Bank of Canada series as a list of (date, value) pairs."""
    response = requests.get(
        f"{BASE_URL}/{code}/json",
        params={"start_date": start_date},
        timeout=30,
    )
    response.raise_for_status()
    save_raw(code, response.text)
    rows = parse_observations(response.json(), code)
    logger.info("Fetched %s rows for %s", len(rows), code)
    return rows


def save_raw(code, text):
    """Save the response exactly as received, before any processing."""
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    path = RAW_DIR / f"{code}_{date.today()}.json"
    path.write_text(text, encoding="utf-8")


def parse_observations(data, code):
    """Turn the JSON into (date, value) pairs, skipping blank values."""
    rows = []
    for obs in data["observations"]:
        value = obs.get(code, {}).get("v")
        if not value:
            continue
        rows.append((date.fromisoformat(obs["d"]), Decimal(value)))
    return rows