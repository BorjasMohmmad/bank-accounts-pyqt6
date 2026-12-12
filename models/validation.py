"""Validation of text typed by the user."""
import math

from models.errors import ValidationError

MAX_NAME_LENGTH: int = 40
MAX_AMOUNT: float = 1_000_000_000


def validate_name(text: str) -> str:
    """Return a cleaned customer name or raise ValidationError."""
    name = " ".join(text.split())
    if not name:
        raise ValidationError("Please enter the customer's name.")
    if len(name) > MAX_NAME_LENGTH:
        raise ValidationError(f"Names can be at most {MAX_NAME_LENGTH} characters.")
    if "," in name or not all(ch.isalpha() or ch in " -'." for ch in name):
        raise ValidationError("Names may only contain letters, spaces, - ' and .")
    return name


def validate_amount(text: str, allow_zero: bool = False) -> float:
    """Convert text to a money amount (rounded to cents) or raise ValidationError."""
    cleaned = text.strip().replace("$", "")
    if not cleaned:
        raise ValidationError("Please enter an amount.")
    try:
        amount = float(cleaned)
    except ValueError:
        raise ValidationError("The amount must be a number, such as 25.50.") from None
    if math.isnan(amount) or math.isinf(amount):
        raise ValidationError("The amount must be a number, such as 25.50.")
    if amount < 0 or (amount == 0 and not allow_zero):
        raise ValidationError("The amount must be greater than zero.")
    if amount > MAX_AMOUNT:
        raise ValidationError("That amount is too large.")
    return round(amount, 2)
