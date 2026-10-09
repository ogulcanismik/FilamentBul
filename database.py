import datetime
import logging
import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path

from normalize import parse_price

ROOT = Path(__file__).resolve().parent
DB_PATH = Path(os.environ.get("FILAMENT_DB", ROOT / "filament_takip.db"))

logger = logging.getLogger(__name__)


@contextmanager
def connect():
    connection = sqlite3.connect(DB_PATH)
    try:
        connection.execute("PRAGMA foreign_keys = ON")
        yield connection
        connection.commit()
    finally:
        connection.close()


def init_db() -> None:
    with connect() as connection:
        connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                brand TEXT,
                material TEXT
            );

            CREATE TABLE IF NOT EXISTS sites (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                base_url TEXT
            );

            CREATE TABLE IF NOT EXISTS price_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_id INTEGER,
                site_id INTEGER,
                price REAL,
                currency TEXT DEFAULT 'TL',
                stock_status BOOLEAN,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (product_id) REFERENCES products (id),
                FOREIGN KEY (site_id) REFERENCES sites (id)
            );

            CREATE INDEX IF NOT EXISTS idx_price_lookup
                ON price_history (product_id, site_id, timestamp);
            """
        )
        columns = {row[1] for row in connection.execute("PRAGMA table_info(products)")}
        if "material" not in columns:
            connection.execute("ALTER TABLE products ADD COLUMN material TEXT")

        for statement in (
            "CREATE UNIQUE INDEX IF NOT EXISTS idx_products_name ON products(name)",
            "CREATE UNIQUE INDEX IF NOT EXISTS idx_sites_name ON sites(name)",
        ):
            try:
                connection.execute(statement)
            except sqlite3.IntegrityError:
                logger.warning("Skipped unique index; duplicate rows already exist")

    logger.info("Database ready at %s", DB_PATH)


def save_prices(rows: list[tuple[str, str, str, str]], site_name: str, site_url: str) -> None:
    saved = 0
    skipped = 0
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with connect() as connection:
        connection.execute(
            "INSERT OR IGNORE INTO sites (name, base_url) VALUES (?, ?)",
            (site_name, site_url),
        )
        site_id = connection.execute(
            "SELECT id FROM sites WHERE name = ?",
            (site_name,),
        ).fetchone()[0]

        for name, raw_price, brand, material in rows:
            if brand.lower() == "other" or material.lower() == "other":
                logger.warning("Skipping unrecognized product: %s", name)
                skipped += 1
                continue

            price = parse_price(raw_price)
            if price is None:
                logger.warning("Skipping unreadable price for %s: %s", name, raw_price)
                skipped += 1
                continue

            connection.execute(
                "INSERT OR IGNORE INTO products (name, brand, material) VALUES (?, ?, ?)",
                (name, brand, material),
            )
            product_id = connection.execute(
                "SELECT id FROM products WHERE name = ?",
                (name,),
            ).fetchone()[0]
            connection.execute(
                """
                INSERT INTO price_history (
                    product_id, site_id, price, currency, stock_status, timestamp
                )
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (product_id, site_id, price, "TL", 1, timestamp),
            )
            saved += 1

    logger.info("%s: saved %s prices, skipped %s", site_name, saved, skipped)
