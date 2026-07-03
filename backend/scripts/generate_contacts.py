#!/usr/bin/env python
"""
generate_contacts.py
====================
Seed the Phonebook database with 10,000 realistic fake contacts.

Usage (from backend/ directory):
    python scripts/generate_contacts.py

Options (env vars or CLI flags):
    --count   N       Number of contacts to generate (default: 10_000)
    --batch   N       Rows per INSERT batch      (default: 500)
    --db-url  DSN     Sync PostgreSQL DSN         (default: read from .env)
    --clear           Truncate the contacts table first
    --quiet           Suppress progress output

Design goals
------------
* Uses psycopg2 + execute_values for the fastest possible bulk insert
  (single round-trip per batch, server-side value parsing).
* Faker generates varied international data across 10+ locales.
* Guarantees uniqueness of phone numbers AND email addresses in memory
  before any DB round-trip, so there are zero constraint violations.
* Phone numbers are always valid E.164 format, matching the app's
  phonenumbers-based validator.
"""

from __future__ import annotations

import argparse
import os
import random
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

# ── Dependency checks ────────────────────────────────────────────────────────

def _require(module: str, pip_name: str) -> None:
    try:
        __import__(module)
    except ImportError:
        print(f"[ERROR] '{pip_name}' is not installed.")
        print(f"        Run:  pip install {pip_name}")
        sys.exit(1)

_require("faker",    "faker")
_require("psycopg2", "psycopg2-binary")
_require("dotenv",   "python-dotenv")

import psycopg2
import psycopg2.extras
from faker import Faker
from dotenv import load_dotenv

# ── Constants ────────────────────────────────────────────────────────────────

# Locales for realistic international variety
LOCALES = [
    "en_US", "en_GB", "en_AU", "en_CA",
    "fr_FR", "de_DE", "es_ES", "it_IT",
    "pt_BR", "nl_NL", "pl_PL", "sv_SE",
    "ja_JP", "ko_KR", "zh_CN",
]

# Country calling codes paired with their locale(s) – guarantees valid E.164
COUNTRY_CODES: list[tuple[str, int]] = [
    ("US", 1),  ("GB", 44), ("AU", 61), ("CA", 1),
    ("FR", 33), ("DE", 49), ("ES", 34), ("IT", 39),
    ("BR", 55), ("NL", 31), ("PL", 48), ("SE", 46),
    ("IN", 91), ("JP", 81), ("KR", 82),
]

DEFAULT_COUNT = 10_000
DEFAULT_BATCH = 500

# ── CLI ───────────────────────────────────────────────────────────────────────

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Seed the Phonebook database with fake contacts.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--count",  type=int, default=DEFAULT_COUNT,
                        help="Number of contacts to generate")
    parser.add_argument("--batch",  type=int, default=DEFAULT_BATCH,
                        help="Rows per INSERT batch")
    parser.add_argument("--db-url", type=str, default=None,
                        help="Sync PostgreSQL DSN (overrides .env)")
    parser.add_argument("--clear",  action="store_true",
                        help="TRUNCATE the contacts table before inserting")
    parser.add_argument("--quiet",  action="store_true",
                        help="Suppress progress output")
    return parser.parse_args()

# ── DSN helpers ───────────────────────────────────────────────────────────────

def _async_to_sync_dsn(url: str) -> str:
    """Convert asyncpg DSN → psycopg2 DSN."""
    return (
        url
        .replace("postgresql+asyncpg://", "postgresql://")
        .replace("postgres+asyncpg://",   "postgresql://")
    )

def resolve_dsn(cli_url: str | None) -> str:
    # 1. Explicit CLI flag
    if cli_url:
        return _async_to_sync_dsn(cli_url)

    # 2. .env file next to this script or in parent (backend/) directory
    script_dir = Path(__file__).resolve().parent
    for candidate in (script_dir / ".env", script_dir.parent / ".env"):
        if candidate.exists():
            load_dotenv(candidate)
            break

    raw = os.environ.get("DATABASE_URL", "")
    if raw:
        return _async_to_sync_dsn(raw)

    # 3. Sensible default (matches docker-compose)
    return "postgresql://postgres:postgres@localhost:5433/phonebook"

# ── Phone-number generation ───────────────────────────────────────────────────

def _e164_phone(fake: Faker, rng: random.Random) -> str:
    """
    Generate a valid-looking E.164 phone number.

    Strategy: pick a country code, generate 7-9 random subscriber digits,
    combine.  We deliberately avoid using Faker's phone_number() because it
    often produces non-E.164 formats (dashes, spaces, extensions, etc.).
    """
    _, calling_code = rng.choice(COUNTRY_CODES)
    # Subscriber number length varies by country; 8 digits is universally safe
    subscriber_digits = rng.randint(8, 9)
    # Ensure the first digit isn't 0 (many countries forbid leading zeros)
    first = str(rng.randint(1, 9))
    rest  = "".join(str(rng.randint(0, 9)) for _ in range(subscriber_digits - 1))
    return f"+{calling_code}{first}{rest}"

# ── Data generation ───────────────────────────────────────────────────────────

def generate_contacts(
    count: int,
    quiet: bool = False,
) -> list[tuple[str, str, str | None, str | None]]:
    """
    Return a list of (name, phone_number, email, address) tuples.

    Uniqueness is enforced in-memory for both phone_number and email.
    ~15% of contacts deliberately have no email (mirrors real phonebooks).
    ~20% have no address.
    """
    fake  = Faker(LOCALES)
    Faker.seed(0)          # reproducible across runs (remove for true randomness)
    rng   = random.Random(42)

    seen_phones: set[str] = set()
    seen_emails: set[str] = set()
    records: list[tuple] = []

    if not quiet:
        print(f"  Generating {count:,} contacts …", flush=True)

    attempts = 0
    while len(records) < count:
        attempts += 1
        # Safety valve — should never be needed with 10k contacts
        if attempts > count * 20:
            print(f"[WARN] Could only generate {len(records):,} unique contacts "
                  f"after {attempts:,} attempts.")
            break

        name = fake.name()

        # ── Phone (required, must be unique) ──────────────────────────────
        phone = _e164_phone(fake, rng)
        if phone in seen_phones:
            continue
        seen_phones.add(phone)

        # ── Email (optional, must be unique when present) ─────────────────
        email: str | None = None
        if rng.random() > 0.15:   # 85% have email
            # Build a deterministic-but-unique email from the name + counter
            local = (
                name.lower()
                    .replace(" ", ".")
                    .replace("'", "")
                    .replace("-", "")
                [:30]  # keep it reasonable
            )
            domain = fake.free_email_domain()
            candidate = f"{local}.{len(records)}@{domain}"
            if candidate not in seen_emails:
                seen_emails.add(candidate)
                email = candidate

        # ── Address (optional) ────────────────────────────────────────────
        address: str | None = None
        if rng.random() > 0.20:   # 80% have address
            address = fake.address().replace("\n", ", ")

        records.append((name, phone, email, address))

        if not quiet and len(records) % 1000 == 0:
            print(f"    … {len(records):,} / {count:,} generated", flush=True)

    return records

# ── Bulk insert ───────────────────────────────────────────────────────────────

INSERT_SQL = """
INSERT INTO contacts (name, phone_number, email, address, created_at)
VALUES %s
ON CONFLICT DO NOTHING
"""

def bulk_insert(
    conn,
    records: list[tuple],
    batch_size: int,
    quiet: bool,
) -> int:
    """Insert records in batches using execute_values. Returns inserted count."""
    now = datetime.now(tz=timezone.utc)
    rows = [(name, phone, email, addr, now) for name, phone, email, addr in records]

    inserted = 0
    total_batches = (len(rows) + batch_size - 1) // batch_size

    with conn.cursor() as cur:
        for i in range(0, len(rows), batch_size):
            batch = rows[i : i + batch_size]
            psycopg2.extras.execute_values(cur, INSERT_SQL, batch, page_size=batch_size)
            inserted += cur.rowcount if cur.rowcount != -1 else len(batch)
            conn.commit()

            if not quiet:
                batch_num = i // batch_size + 1
                pct = batch_num / total_batches * 100
                print(
                    f"    Batch {batch_num:>4}/{total_batches}  "
                    f"({pct:5.1f}%)  "
                    f"{min(i + batch_size, len(rows)):>6,} rows sent",
                    flush=True,
                )

    return inserted

# ── Main ──────────────────────────────────────────────────────────────────────

def main() -> None:
    # Force UTF-8 output so Windows terminals don't fail on non-ASCII chars
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    args = parse_args()

    dsn = resolve_dsn(args.db_url)
    if not args.quiet:
        # Mask password in output
        safe_dsn = dsn.split("@")[-1] if "@" in dsn else dsn
        print(f"\n{'-' * 55}")
        print(f"  Phonebook contact seeder")
        print(f"{'-' * 55}")
        print(f"  Target DB : {safe_dsn}")
        print(f"  Contacts  : {args.count:,}")
        print(f"  Batch size: {args.batch:,}")
        print(f"{'-' * 55}\n")

    # ── Connect ───────────────────────────────────────────────────────────
    try:
        conn = psycopg2.connect(dsn)
    except psycopg2.OperationalError as exc:
        print(f"[ERROR] Cannot connect to database:\n  {exc}")
        sys.exit(1)

    try:
        # ── Optional truncate ──────────────────────────────────────────────
        if args.clear:
            if not args.quiet:
                print("  Truncating contacts table …")
            with conn.cursor() as cur:
                cur.execute("TRUNCATE TABLE contacts RESTART IDENTITY CASCADE")
            conn.commit()
            if not args.quiet:
                print("  Done.\n")

        # ── Count existing rows ────────────────────────────────────────────
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) FROM contacts")
            existing: int = cur.fetchone()[0]

        if not args.quiet:
            print(f"  Existing rows: {existing:,}\n")

        # ── Generate ───────────────────────────────────────────────────────
        t0 = time.perf_counter()
        records = generate_contacts(args.count, quiet=args.quiet)
        gen_time = time.perf_counter() - t0

        if not args.quiet:
            print(f"\n  Generated {len(records):,} records in {gen_time:.2f}s\n")
            print("  Inserting into database …")

        # ── Insert ─────────────────────────────────────────────────────────
        t1 = time.perf_counter()
        inserted = bulk_insert(conn, records, args.batch, args.quiet)
        ins_time = time.perf_counter() - t1

        # ── Final count ────────────────────────────────────────────────────
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) FROM contacts")
            final: int = cur.fetchone()[0]

        if not args.quiet:
            skipped = len(records) - inserted
            print(f"\n{'-' * 55}")
            print(f"  [OK] Inserted  : {inserted:>8,} rows  ({ins_time:.2f}s)")
            if skipped:
                print(f"  [!!] Skipped   : {skipped:>8,} rows  (duplicates in DB)")
            print(f"  Total rows  : {final:>8,}")
            print(f"  Total time  : {gen_time + ins_time:.2f}s")
            print(f"{'-' * 55}\n")
        else:
            print(f"Done. {inserted:,} contacts inserted. Total in DB: {final:,}.")

    finally:
        conn.close()


if __name__ == "__main__":
    main()
