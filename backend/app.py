"""
Visitor-counter API — the "application" tier of a 3-tier app.

Tier 1 (presentation): the frontend (nginx + static JS) calls this API.
Tier 2 (application):   this Flask service (what you are reading).
Tier 3 (data):          PostgreSQL, reached over the Docker network.

Teaching notes
--------------
* Config comes from environment variables only (12-factor). Never hard-code
  secrets — see .env.example and the CI secret-scan job.
* Logs are written to BOTH stdout (so `docker logs` works) and a file under
  LOG_DIR, which Compose bind-mounts to the host so students can `tail` them.
"""

import logging
import os
import time
from logging.handlers import RotatingFileHandler

import psycopg2
from flask import Flask, jsonify
from psycopg2 import OperationalError

# --- Configuration (environment-driven) -----------------------------------
DB_HOST = os.getenv("DB_HOST", "db")
DB_PORT = int(os.getenv("DB_PORT", "5432"))
DB_NAME = os.getenv("DB_NAME", "appdb")
DB_USER = os.getenv("DB_USER", "appuser")
DB_PASSWORD = os.getenv("DB_PASSWORD", "changeme")
LOG_DIR = os.getenv("LOG_DIR", "/var/log/app")
APP_PORT = int(os.getenv("APP_PORT", "8000"))

# --- Logging: stdout + rotating file --------------------------------------
os.makedirs(LOG_DIR, exist_ok=True)
log_format = "%(asctime)s %(levelname)s [%(name)s] %(message)s"
logging.basicConfig(level=logging.INFO, format=log_format)
logger = logging.getLogger("visitor-api")
file_handler = RotatingFileHandler(
    os.path.join(LOG_DIR, "app.log"), maxBytes=1_000_000, backupCount=3
)
file_handler.setFormatter(logging.Formatter(log_format))
logger.addHandler(file_handler)

app = Flask(__name__)


def get_connection():
    """Open a new DB connection. Caller is responsible for closing it."""
    return psycopg2.connect(
        host=DB_HOST,
        port=DB_PORT,
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
        connect_timeout=5,
    )


def init_db(retries: int = 10, delay: int = 3) -> None:
    """Create the counter table and seed one row. Retries while the DB boots."""
    last_error = None
    for attempt in range(1, retries + 1):
        try:
            conn = get_connection()
            conn.autocommit = True
            with conn.cursor() as cur:
                cur.execute(
                    "CREATE TABLE IF NOT EXISTS visits ("
                    "  id INT PRIMARY KEY,"
                    "  count BIGINT NOT NULL DEFAULT 0"
                    ")"
                )
                cur.execute(
                    "INSERT INTO visits (id, count) VALUES (1, 0) "
                    "ON CONFLICT (id) DO NOTHING"
                )
            conn.close()
            logger.info("Database initialised (attempt %s)", attempt)
            return
        except OperationalError as exc:  # DB not ready yet
            last_error = exc
            logger.warning("DB not ready (attempt %s/%s): %s", attempt, retries, exc)
            time.sleep(delay)
    raise RuntimeError(f"Could not initialise database: {last_error}")


@app.get("/api/health")
def health():
    """Liveness + DB connectivity check. Used by the Docker healthcheck."""
    try:
        conn = get_connection()
        conn.close()
        return jsonify(status="ok", database="reachable"), 200
    except OperationalError as exc:
        logger.error("Health check failed: %s", exc)
        return jsonify(status="degraded", database="unreachable"), 503


@app.post("/api/visits")
def record_visit():
    """Increment and return the visit counter (the write path through all 3 tiers)."""
    conn = get_connection()
    conn.autocommit = True
    with conn.cursor() as cur:
        cur.execute("UPDATE visits SET count = count + 1 WHERE id = 1 RETURNING count")
        count = cur.fetchone()[0]
    conn.close()
    logger.info("Visit recorded, new count=%s", count)
    return jsonify(count=count), 200


@app.get("/api/visits")
def get_visits():
    """Read the current visit counter without incrementing it."""
    conn = get_connection()
    with conn.cursor() as cur:
        cur.execute("SELECT count FROM visits WHERE id = 1")
        row = cur.fetchone()
    conn.close()
    return jsonify(count=row[0] if row else 0), 200


if __name__ == "__main__":
    init_db()
    logger.info("Starting API on port %s", APP_PORT)
    app.run(host="0.0.0.0", port=APP_PORT)
