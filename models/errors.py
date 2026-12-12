"""Custom exceptions used across the bank application."""


class BankError(Exception):
    """Base class for all errors the user should be told about."""


class ValidationError(BankError):
    """Raised when keyboard input is not acceptable."""


class TransactionError(BankError):
    """Raised when a deposit or withdrawal is refused."""


class StorageError(BankError):
    """Raised when the CSV file cannot be read or written."""
