import os

import psycopg2
from dotenv import load_dotenv

load_dotenv()


def get_connection():
    """Return a connection to the project database."""
    database_url = os.environ["DATABASE_URL"]
    return psycopg2.connect(database_url)