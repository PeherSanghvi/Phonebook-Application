import re

import phonenumbers
from email_validator import EmailNotValidError, validate_email


def validate_phone_number(phone: str) -> None:
    if not phone or not isinstance(phone, str):
        raise ValueError("Phone number is required")

    if not re.match(r"^\+\d{5,19}$", phone):
        raise ValueError(
            "Phone number must start with '+' followed by 5-19 digits "
            "(e.g., +1234567890)"
        )

    try:
        parsed = phonenumbers.parse(phone, None)
        if not phonenumbers.is_valid_number(parsed):
            raise ValueError(
                f"Invalid phone number: {phone}. Please provide a valid number "
                "in E.164 format (e.g., +1234567890, +447911123456)"
            )
    except phonenumbers.NumberParseException as exc:
        raise ValueError(
            f"Could not parse phone number: {phone}. Error: {str(exc)}"
        ) from exc


def validate_email_format(email: str) -> None:
    if not email or not isinstance(email, str):
        raise ValueError("Email must be a non-empty string")

    try:
        validate_email(email, check_deliverability=False)
    except EmailNotValidError as exc:
        raise ValueError(f"Invalid email format: {str(exc)}") from exc


def normalize_phone_number(phone: str) -> str:
    try:
        parsed = phonenumbers.parse(phone, None)
        if not phonenumbers.is_valid_number(parsed):
            raise ValueError(f"Invalid phone number: {phone}")
        return phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.E164)
    except phonenumbers.NumberParseException as exc:
        raise ValueError(f"Could not parse phone number: {str(exc)}") from exc