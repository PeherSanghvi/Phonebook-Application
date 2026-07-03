from typing import Optional

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.contact import Contact
from app.repositories.contact import ContactRepository
from app.schemas.contact import (
    ContactCreate,
    ContactInDB,
    ContactResponse,
    ContactSearchParams,
    ContactUpdate,
    PaginatedContactResponse,
    SuggestionsResponse,
)


class ContactService:
    def __init__(self, db: AsyncSession):
        self.repository = ContactRepository(db)

    async def get_suggestions(
        self,
        query: str,
        limit: int = 10,
    ) -> SuggestionsResponse:
        """Return distinct contact names that contain *query* (case-insensitive).

        Returns an empty suggestions list when the query is blank.
        """
        query = query.strip()
        if not query:
            return SuggestionsResponse(suggestions=[], count=0)

        names = await self.repository.get_name_suggestions(
            query=query,
            limit=max(1, min(limit, 10)),  # hard-cap at 10
        )
        return SuggestionsResponse(suggestions=names, count=len(names))

    async def get_contact(self, contact_id: int) -> Contact:
        contact = await self.repository.get_by_id(contact_id)
        if not contact:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Contact with ID {contact_id} not found",
            )
        return contact

    async def list_contacts(
        self,
        params: ContactSearchParams,
    ) -> PaginatedContactResponse:
        effective_limit = params.effective_limit
        skip = (params.page - 1) * effective_limit

        contacts, total = await self.repository.get_all(
            skip=skip,
            limit=effective_limit,
            search_query=params.effective_search,
        )

        total_pages = (total + effective_limit - 1) // effective_limit if effective_limit else 0

        return PaginatedContactResponse(
            items=[ContactInDB.model_validate(c) for c in contacts],
            total=total,
            page=params.page,
            limit=effective_limit,
            total_pages=total_pages,
        )

    async def create_contact(self, contact_data: ContactCreate) -> ContactResponse:
        if await self.repository.exists_by_phone(contact_data.phone_number):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Contact with phone number {contact_data.phone_number} already exists",
            )

        if contact_data.email and await self.repository.exists_by_email(contact_data.email):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Contact with email {contact_data.email} already exists",
            )

        contact = await self.repository.create(contact_data)

        return ContactResponse(
            success=True,
            message="Contact created successfully",
            data=ContactInDB.model_validate(contact),
        )

    async def update_contact(
        self,
        contact_id: int,
        contact_data: ContactUpdate,
    ) -> ContactResponse:
        contact = await self.get_contact(contact_id)

        if contact_data.phone_number and contact_data.phone_number != contact.phone_number:
            if await self.repository.exists_by_phone(
                contact_data.phone_number, exclude_id=contact_id
            ):
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"Contact with phone number {contact_data.phone_number} already exists",
                )

        if contact_data.email and contact_data.email != contact.email:
            if await self.repository.exists_by_email(
                contact_data.email, exclude_id=contact_id
            ):
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"Contact with email {contact_data.email} already exists",
                )

        updated_contact = await self.repository.update(contact, contact_data)

        return ContactResponse(
            success=True,
            message="Contact updated successfully",
            data=ContactInDB.model_validate(updated_contact),
        )

    async def delete_contact(self, contact_id: int) -> ContactResponse:
        contact = await self.get_contact(contact_id)
        await self.repository.delete(contact)

        return ContactResponse(
            success=True,
            message="Contact deleted successfully",
            data=None,
        )