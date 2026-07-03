from typing import Optional, Sequence

from sqlalchemy import func, literal, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.contact import Contact
from app.schemas.contact import ContactCreate, ContactUpdate


class ContactRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    # ── Single-row lookups (all hit btree indexes) ─────────────────────────

    async def get_by_id(self, contact_id: int) -> Optional[Contact]:
        result = await self.db.execute(
            select(Contact).where(Contact.id == contact_id)
        )
        return result.scalar_one_or_none()

    async def get_by_phone(self, phone_number: str) -> Optional[Contact]:
        result = await self.db.execute(
            select(Contact).where(Contact.phone_number == phone_number)
        )
        return result.scalar_one_or_none()

    async def get_by_email(self, email: str) -> Optional[Contact]:
        result = await self.db.execute(
            select(Contact).where(Contact.email == email)
        )
        return result.scalar_one_or_none()

    # ── Suggestions (GIN trigram index + index-only scan on name) ──────────

    async def get_name_suggestions(
        self,
        query: str,
        limit: int = 10,
    ) -> list[str]:
        """Return up to *limit* distinct contact names that contain *query*.

        The GIN trigram index on ``name`` (``ix_contacts_name_trgm``) makes
        the ILIKE scan sub-millisecond.  We project only the ``name`` column
        so Postgres can satisfy the query as an index-only scan.
        """
        search_pattern = f"%{query}%"
        stmt = (
            select(Contact.name)
            .where(Contact.name.ilike(search_pattern))
            .distinct()
            .order_by(Contact.name)
            .limit(limit)
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    # ── Paginated list + count ─────────────────────────────────────────────

    async def get_all(
        self,
        skip: int = 0,
        limit: int = 10,
        search_query: Optional[str] = None,
    ) -> tuple[Sequence[Contact], int]:
        """Fetch one page of contacts and the total matching count.

        Performance notes
        -----------------
        * No search:    ORDER BY created_at DESC uses ``ix_contacts_created_at_desc``
                        (index scan, no Sort node).  COUNT(*) uses a fast index scan on
                        the pk_contacts primary-key index.
        * With search:  ILIKE conditions on name / phone_number use the GIN trigram
                        indexes (``ix_contacts_name_trgm`` / ``ix_contacts_phone_number_trgm``),
                        reducing the search from O(N) sequential scan to O(matches).
        """
        # Build the shared WHERE clause once
        filter_clause = None
        if search_query:
            search_query = search_query.strip()
            if search_query.isdigit():
                search_query = "+" + search_query
            pattern = f"%{search_query}%"
            filter_clause = or_(
                Contact.name.ilike(pattern),
                Contact.phone_number.ilike(pattern),
            )

        # ── COUNT query ────────────────────────────────────────────────────
        # func.count('*') avoids loading any column values; Postgres resolves
        # it from the smallest available index (primary key) when there is no
        # WHERE clause, and from the trigram indexes when there is one.
        count_stmt = select(func.count()).select_from(Contact)
        if filter_clause is not None:
            count_stmt = count_stmt.where(filter_clause)

        count_result = await self.db.execute(count_stmt)
        total: int = count_result.scalar() or 0

        # ── Data query ─────────────────────────────────────────────────────
        data_stmt = select(Contact)
        if filter_clause is not None:
            data_stmt = data_stmt.where(filter_clause)

        data_stmt = (
            data_stmt
            .order_by(Contact.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        result = await self.db.execute(data_stmt)
        return result.scalars().all(), total

    # ── Existence checks (project only literal(1), not full rows) ──────────

    async def exists_by_phone(
        self,
        phone_number: str,
        exclude_id: Optional[int] = None,
    ) -> bool:
        """Check phone uniqueness without loading the full contact row."""
        stmt = (
            select(literal(1))
            .select_from(Contact)
            .where(Contact.phone_number == phone_number)
        )
        if exclude_id is not None:
            stmt = stmt.where(Contact.id != exclude_id)
        result = await self.db.execute(stmt)
        return result.scalar() is not None

    async def exists_by_email(
        self,
        email: str,
        exclude_id: Optional[int] = None,
    ) -> bool:
        """Check email uniqueness without loading the full contact row."""
        stmt = (
            select(literal(1))
            .select_from(Contact)
            .where(Contact.email == email)
        )
        if exclude_id is not None:
            stmt = stmt.where(Contact.id != exclude_id)
        result = await self.db.execute(stmt)
        return result.scalar() is not None

    # ── Mutations ──────────────────────────────────────────────────────────

    async def create(self, contact_data: ContactCreate) -> Contact:
        db_contact = Contact(
            name=contact_data.name,
            phone_number=contact_data.phone_number,
            email=contact_data.email,
            address=contact_data.address,
        )
        self.db.add(db_contact)
        await self.db.flush()
        await self.db.refresh(db_contact)
        return db_contact

    async def update(
        self,
        contact: Contact,
        contact_data: ContactUpdate,
    ) -> Contact:
        update_data = contact_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(contact, field, value)
        self.db.add(contact)
        await self.db.flush()
        await self.db.refresh(contact)
        return contact

    async def delete(self, contact: Contact) -> None:
        await self.db.delete(contact)
        await self.db.flush()