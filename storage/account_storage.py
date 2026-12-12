"""Saving and loading accounts in a CSV file."""
import csv
import os
import tempfile

from models.accounts import Account, SavingAccount
from models.errors import StorageError

FIELD_NAMES: list[str] = ["name", "type", "balance", "deposit_count"]


class AccountStorage:
    """Reads and writes the list of accounts to a CSV file."""

    def __init__(self, file_path: str) -> None:
        """Remember where the CSV file lives."""
        self.__file_path: str = file_path

    def load_accounts(self) -> list[Account]:
        """Load all accounts; a missing file means no accounts yet.

        Raises:
            StorageError: If the file cannot be read or has bad data.
        """
        if not os.path.exists(self.__file_path):
            return []
        accounts: list[Account] = []
        try:
            with open(self.__file_path, newline="", encoding="utf-8") as file:
                for row in csv.DictReader(file):
                    accounts.append(self.__row_to_account(row))
        except (OSError, KeyError, ValueError) as error:
            raise StorageError(f"Could not read {self.__file_path}: {error}") from error
        return accounts

    def save_accounts(self, accounts: list[Account]) -> None:
        """Write all accounts to the CSV file safely.

        The data is written to a temporary file first so a failure cannot
        destroy the existing file.

        Raises:
            StorageError: If the file cannot be written.
        """
        folder = os.path.dirname(os.path.abspath(self.__file_path))
        temp_path = ""
        try:
            os.makedirs(folder, exist_ok=True)
            with tempfile.NamedTemporaryFile(
                    "w", newline="", encoding="utf-8", dir=folder,
                    delete=False, suffix=".tmp") as file:
                temp_path = file.name
                writer = csv.DictWriter(file, fieldnames=FIELD_NAMES)
                writer.writeheader()
                for account in accounts:
                    writer.writerow({
                        "name": account.get_name(),
                        "type": account.get_account_type(),
                        "balance": f"{account.get_balance():.2f}",
                        "deposit_count": account.get_deposit_count(),
                    })
            os.replace(temp_path, self.__file_path)
        except OSError as error:
            if temp_path and os.path.exists(temp_path):
                os.remove(temp_path)
            raise StorageError(f"Could not save to {self.__file_path}: {error}") from error

    @staticmethod
    def __row_to_account(row: dict[str, str]) -> Account:
        """Turn one CSV row into an Account or SavingAccount object."""
        name, balance = row["name"], float(row["balance"])
        if row["type"] == SavingAccount.ACCOUNT_TYPE:
            return SavingAccount(name, balance, int(row["deposit_count"]))
        return Account(name, balance)
