from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.utils.validators import validate_phone_number, validate_email_format


class ContactBase(BaseModel):
    name: str = Field(
        ...,
        min_length=1,
        max_length=255,
        description="Contact's full name",
        examples=["John Doe"],
    )
    
    phone_number: str = Field(
        ...,
        min_length=5,
        max_length=20,
        description="Phone number in E.164 format",
        examples=["+1234567890"],
    )
    
    email: Optional[str] = Field(
        default=None,
        max_length=255,
        description="Optional email address",
        examples=["john.doe@example.com"],
    )
    
    address: Optional[str] = Field(
        default=None,
        max_length=1000,
        description="Optional physical address",
        examples=["123 Main St, City, Country"],
    )

    @field_validator("name")
    @classmethod
    def validate_name_not_empty(cls, value: str) -> str:
        stripped = value.strip()
        if not stripped:
            raise ValueError("Name cannot be empty or contain only whitespace")
        return stripped

    @field_validator("phone_number")
    @classmethod
    def validate_phone(cls, value: str) -> str:
        validate_phone_number(value)
        return value

    @field_validator("email")
    @classmethod
    def validate_email(cls, value: Optional[str]) -> Optional[str]:
        if value is None or value.strip() == "":
            return None
        validate_email_format(value)
        return value.lower().strip()


class ContactCreate(ContactBase):
    pass


class ContactUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    
    name: Optional[str] = Field(default=None, min_length=1, max_length=255)
    phone_number: Optional[str] = Field(default=None, min_length=5, max_length=20)
    email: Optional[str] = Field(default=None, max_length=255)
    address: Optional[str] = Field(default=None, max_length=1000)

    @field_validator("name")
    @classmethod
    def validate_name_not_empty(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return None
        stripped = value.strip()
        if not stripped:
            raise ValueError("Name cannot be empty or contain only whitespace")
        return stripped

    @field_validator("phone_number")
    @classmethod
    def validate_phone(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return None
        validate_phone_number(value)
        return value

    @field_validator("email")
    @classmethod
    def validate_email(cls, value: Optional[str]) -> Optional[str]:
        if value is None or value.strip() == "":
            return None
        validate_email_format(value)
        return value.lower().strip()


class ContactInDB(ContactBase):
    model_config = ConfigDict(from_attributes=True)
    
    id: int = Field(..., description="Unique identifier", examples=[1])
    created_at: datetime = Field(..., description="Timestamp when created")


class ContactResponse(BaseModel):
    success: bool = Field(default=True)
    message: str = Field(default="Operation completed successfully")
    data: Optional[ContactInDB] = Field(default=None)


class PaginatedContactResponse(BaseModel):
    """Paginated response for GET /api/v1/contacts."""
    items: List[ContactInDB] = Field(default_factory=list, description="List of contacts on the current page")
    page: int = Field(default=1, description="Current page number")
    limit: int = Field(default=10, description="Number of items per page")
    total: int = Field(default=0, description="Total number of matching contacts")
    total_pages: int = Field(default=0, description="Total number of pages")


class ContactSearchParams(BaseModel):
    """Query parameters for listing/searching contacts."""
    # Accept both 'q' (legacy) and 'search' (new)
    q: Optional[str] = Field(default=None, max_length=255)
    search: Optional[str] = Field(default=None, max_length=255)
    page: int = Field(default=1, ge=1)
    # Accept both 'per_page' (legacy) and 'limit' (new)
    per_page: int = Field(default=10, ge=1, le=100)
    limit: Optional[int] = Field(default=None, ge=1, le=100)

    @property
    def effective_search(self) -> Optional[str]:
        """Return the search term, preferring 'search' over legacy 'q'."""
        return self.search if self.search is not None else self.q

    @property
    def effective_limit(self) -> int:
        """Return the page size, preferring 'limit' over legacy 'per_page'."""
        return self.limit if self.limit is not None else self.per_page


class SuggestionsResponse(BaseModel):
    """Response for GET /api/v1/contacts/suggestions."""

    suggestions: List[str] = Field(
        default_factory=list,
        description="Distinct contact names matching the query, up to 10 results",
    )
    count: int = Field(
        default=0,
        description="Number of suggestions returned",
    )