"""The Bank class holds every account and answers questions about them."""
from models.accounts import Account
from models.errors import BankError


class Bank:
    """A collection of accounts, identified by unique customer names."""

    def __init__(self, accounts: list[Account] | None = None) -> None:
        """Create a bank, optionally starting with existing accounts."""
        self.__accounts: list[Account] = list(accounts or [])

    def get_accounts(self) -> list[Account]:
        """Return a copy of the account list."""
        return list(self.__accounts)

    def find_account(self, name: str) -> Account | None:
        """Find an account by name, ignoring upper/lower case."""
        for account in self.__accounts:
            if account.get_name().lower() == name.lower():
                return account
        return None

    def add_account(self, account: Account) -> None:
        """Add an account; raises BankError if the name is already used."""
        if self.find_account(account.get_name()) is not None:
            raise BankError(f"An account for '{account.get_name()}' already exists.")
        self.__accounts.append(account)

    def remove_account(self, name: str) -> None:
        """Remove an account by name; raises BankError if it is missing."""
        account = self.find_account(name)
        if account is None:
            raise BankError(f"No account found for '{name}'.")
        self.__accounts.remove(account)

    def get_bank_total(self) -> float:
        """Return the total money held across all accounts."""
        total = 0.0
        for account in self.__accounts:
            total += account.get_balance()
        return total
