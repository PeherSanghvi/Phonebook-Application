from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.contact import (
    ContactCreate,
    ContactListResponse,
    ContactResponse,
    ContactSearchParams,
    ContactUpdate,
)
from app.services.contact import ContactService


class ContactController:
    def __init__(self):
        self.router = APIRouter()
        self._register_routes()

    def _register_routes(self) -> None:

        @self.router.get(
            "/contacts",
            response_model=ContactListResponse,
            summary="List all contacts",
        )
        async def list_contacts(
            q: str | None = Query(default=None, max_length=255),
            page: int = Query(default=1, ge=1),
            per_page: int = Query(default=10, ge=1, le=100),
            db: AsyncSession = Depends(get_db),
        ) -> ContactListResponse:

            # Clean search query
            if q:
                q = q.strip()

                # Fix '+' becoming a space in URL query parameters
                if q.isdigit():
                    q = "+" + q

            params = ContactSearchParams(
                q=q,
                page=page,
                per_page=per_page,
            )

            service = ContactService(db)
            return await service.list_contacts(params)

        @self.router.post(
            "/contacts",
            response_model=ContactResponse,
            status_code=status.HTTP_201_CREATED,
            summary="Create a new contact",
        )
        async def create_contact(
            contact_data: ContactCreate,
            db: AsyncSession = Depends(get_db),
        ) -> ContactResponse:
            service = ContactService(db)
            return await service.create_contact(contact_data)

        @self.router.get(
            "/contacts/{contact_id}",
            response_model=ContactResponse,
            summary="Get contact by ID",
        )
        async def get_contact(
            contact_id: int,
            db: AsyncSession = Depends(get_db),
        ) -> ContactResponse:
            service = ContactService(db)
            contact = await service.get_contact(contact_id)

            return ContactResponse(
                success=True,
                message="Contact retrieved successfully",
                data=contact,
            )

        @self.router.put(
            "/contacts/{contact_id}",
            response_model=ContactResponse,
            summary="Update a contact",
        )
        async def update_contact(
            contact_id: int,
            contact_data: ContactUpdate,
            db: AsyncSession = Depends(get_db),
        ) -> ContactResponse:
            service = ContactService(db)
            return await service.update_contact(contact_id, contact_data)

        @self.router.delete(
            "/contacts/{contact_id}",
            response_model=ContactResponse,
            summary="Delete a contact",
        )
        async def delete_contact(
            contact_id: int,
            db: AsyncSession = Depends(get_db),
        ) -> ContactResponse:
            service = ContactService(db)
            return await service.delete_contact(contact_id)


contact_controller = ContactController()