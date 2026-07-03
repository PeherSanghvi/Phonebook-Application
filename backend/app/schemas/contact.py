from datetime import datetime
from typing import Optional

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


class ContactListResponse(BaseModel):
    success: bool = Field(default=True)
    message: str = Field(default="Contacts retrieved successfully")
    data: list[ContactInDB] = Field(default_factory=list)
    total: int = Field(default=0)
    page: int = Field(default=1)
    per_page: int = Field(default=10)
    total_pages: int = Field(default=0)


class ContactSearchParams(BaseModel):
    q: Optional[str] = Field(default=None, max_length=255)
    page: int = Field(default=1, ge=1)
    per_page: int = Field(default=10, ge=1, le=100)