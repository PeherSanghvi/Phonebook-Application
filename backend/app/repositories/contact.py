from typing import Optional, Sequence

from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.contact import Contact
from app.schemas.contact import ContactCreate, ContactUpdate


class ContactRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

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

    async def get_all(
        self,
        skip: int = 0,
        limit: int = 100,
        search_query: Optional[str] = None,
    ) -> tuple[Sequence[Contact], int]:

        base_query = select(Contact)
        count_query = select(func.count(Contact.id))

        if search_query:
            search_query = search_query.strip()

            if search_query.isdigit():
                search_query = "+" + search_query

            search_pattern = f"%{search_query}%"

            filter_condition = or_(
                Contact.name.ilike(search_pattern),
                Contact.phone_number.ilike(search_pattern),
            )

            base_query = base_query.where(filter_condition)
            count_query = count_query.where(filter_condition)

        count_result = await self.db.execute(count_query)
        total = count_result.scalar() or 0

        base_query = (
            base_query
            .order_by(Contact.created_at.desc())
            .offset(skip)
            .limit(limit)
        )

        result = await self.db.execute(base_query)

        return result.scalars().all(), total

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

    async def exists_by_phone(
        self,
        phone_number: str,
        exclude_id: Optional[int] = None,
    ) -> bool:

        query = select(Contact).where(Contact.phone_number == phone_number)

        if exclude_id is not None:
            query = query.where(Contact.id != exclude_id)

        result = await self.db.execute(query)

        return result.scalar_one_or_none() is not None

    async def exists_by_email(
        self,
        email: str,
        exclude_id: Optional[int] = None,
    ) -> bool:

        query = select(Contact).where(Contact.email == email)

        if exclude_id is not None:
            query = query.where(Contact.id != exclude_id)

        result = await self.db.execute(query)

        return result.scalar_one_or_none() is not None