"""Add performance indexes for 10k+ contacts scale.

Changes:
1. Enable pg_trgm extension (needed for GIN trigram indexes).
2. GIN trigram index on contacts.name        — makes ILIKE '%..%' use the index.
3. GIN trigram index on contacts.phone_number — makes ILIKE '%..%' use the index.
4. btree index on contacts.created_at DESC    — eliminates sort step on paginated list.

The existing btree indexes on name, phone_number, email are kept because they
are used for exact-match lookups (WHERE col = $1, UNIQUE constraints).

Revision ID: d8eb555a3fef
Revises: 001_initial
Create Date: 2026-07-03 14:22:00
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = "d8eb555a3fef"
down_revision: Union[str, None] = "001_initial"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. pg_trgm — required for GIN trigram indexes ─────────────────────────
    op.execute("CREATE EXTENSION IF NOT EXISTS pg_trgm")

    # 2. GIN trigram index: contacts.name ────────────────────────────────────
    #    Makes  WHERE name ILIKE '%query%'  use an index scan instead of
    #    a full sequential scan.  gin_trgm_ops handles case-insensitive
    #    substring matching natively.
    op.execute(
        """
        CREATE INDEX IF NOT EXISTS ix_contacts_name_trgm
        ON contacts
        USING GIN (name gin_trgm_ops)
        """
    )

    # 3. GIN trigram index: contacts.phone_number ────────────────────────────
    op.execute(
        """
        CREATE INDEX IF NOT EXISTS ix_contacts_phone_number_trgm
        ON contacts
        USING GIN (phone_number gin_trgm_ops)
        """
    )

    # 4. btree index: contacts.created_at DESC ───────────────────────────────
    #    The default paginated list is ORDER BY created_at DESC.
    #    A descending btree index lets Postgres satisfy this with an
    #    Index Scan instead of a Sort + Seq Scan.
    op.execute(
        """
        CREATE INDEX IF NOT EXISTS ix_contacts_created_at_desc
        ON contacts (created_at DESC)
        """
    )


def downgrade() -> None:
    op.execute("DROP INDEX IF EXISTS ix_contacts_created_at_desc")
    op.execute("DROP INDEX IF EXISTS ix_contacts_phone_number_trgm")
    op.execute("DROP INDEX IF EXISTS ix_contacts_name_trgm")
    # NOTE: we intentionally do NOT drop pg_trgm — other DB objects may use it.