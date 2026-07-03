from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.contact import (
    ContactCreate,
    ContactResponse,
    ContactSearchParams,
    ContactUpdate,
    PaginatedContactResponse,
    SuggestionsResponse,
)
from app.services.contact import ContactService


def _clean_search_term(term: str | None) -> str | None:
    """Strip whitespace from a search term and restore a leading '+' that
    URL encoding may have dropped from bare digit strings.

    Returns ``None`` for blank/whitespace-only inputs.
    """
    if term is None:
        return None
    term = term.strip()
    if term.isdigit():
        term = "+" + term
    return term or None

class ContactController:
    def __init__(self):
        self.router = APIRouter()
        self._register_routes()

    def _register_routes(self) -> None:

        @self.router.get(
            "/contacts",
            response_model=PaginatedContactResponse,
            summary="List all contacts",
            description=(
                "Retrieve a paginated list of contacts. "
                "Supports `search` (or legacy `q`) for filtering by name or phone number, "
                "and `limit` (or legacy `per_page`) to control page size."
            ),
        )
        async def list_contacts(
            # New params (take priority)
            search: str | None = Query(
                default=None,
                max_length=255,
                description="Filter contacts by name or phone number",
            ),
            limit: int | None = Query(
                default=None,
                ge=1,
                le=100,
                description="Number of contacts per page (default 10)",
            ),
            # Legacy params (kept for backwards compatibility)
            q: str | None = Query(
                default=None,
                max_length=255,
                description="(Legacy) Alias for 'search'",
                include_in_schema=False,
            ),
            per_page: int = Query(
                default=10,
                ge=1,
                le=100,
                description="(Legacy) Alias for 'limit'",
                include_in_schema=False,
            ),
            page: int = Query(default=1, ge=1, description="Page number (1-based)"),
            db: AsyncSession = Depends(get_db),
        ) -> PaginatedContactResponse:

            params = ContactSearchParams(
                search=_clean_search_term(search),
                q=_clean_search_term(q),
                page=page,
                limit=limit,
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
            "/contacts/suggestions",
            response_model=SuggestionsResponse,
            summary="Get contact name suggestions",
            description=(
                "Return up to 10 distinct contact names that contain the query string "
                "(case-insensitive). Designed for autocomplete / typeahead UIs. "
                "Returns an empty list when `q` is blank."
            ),
        )
        async def get_suggestions(
            q: str = Query(
                default="",
                max_length=255,
                description="Search term to match against contact names",
            ),
            db: AsyncSession = Depends(get_db),
        ) -> SuggestionsResponse:
            service = ContactService(db)
            return await service.get_suggestions(query=q)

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