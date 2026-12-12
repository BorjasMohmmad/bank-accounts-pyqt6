"""Controller: connects the window (view) to the bank and the CSV file (model)."""
from models.accounts import Account, SavingAccount
from models.bank import Bank
from models.errors import BankError, StorageError, TransactionError
from models.validation import validate_amount, validate_name
from storage.account_storage import AccountStorage


class BankController:
    """Applies user actions to the bank and saves the result."""

    ACCOUNT_TYPES: list[str] = [Account.ACCOUNT_TYPE, SavingAccount.ACCOUNT_TYPE]

    def __init__(self, bank: Bank, storage: AccountStorage) -> None:
        """Store the bank and storage objects this controller works with."""
        self.__bank: Bank = bank
        self.__storage: AccountStorage = storage

    @classmethod
    def from_storage(cls, storage: AccountStorage) -> "BankController":
        """Build a controller whose bank is loaded from storage.

        Raises:
            StorageError: If the saved accounts cannot be read.
        """
        return cls(Bank(storage.load_accounts()), storage)

    def get_accounts(self) -> list[Account]:
        """Return all accounts for display."""
        return self.__bank.get_accounts()

    def get_total(self) -> float:
        """Return the total money in the bank."""
        return self.__bank.get_bank_total()

    def create_account(self, name_text: str, account_type: str,
                       opening_text: str) -> Account:
        """Validate input, open a new account, and save.

        Raises:
            BankError: For invalid input, duplicate names, or save problems.
        """
        name = validate_name(name_text)
        if account_type == SavingAccount.ACCOUNT_TYPE:
            account: Account = SavingAccount(name)
        else:
            opening = validate_amount(opening_text, allow_zero=True) \
                if opening_text.strip() else 0.0
            account = Account(name, opening)
        self.__bank.add_account(account)
        self.__save_or_undo(lambda: self.__bank.remove_account(name))
        return account

    def deposit(self, name: str, amount_text: str) -> Account:
        """Deposit into the named account and save."""
        account = self.__require_account(name)
        amount = validate_amount(amount_text)
        old_balance, old_count = account.get_balance(), account.get_deposit_count()
        if not account.deposit(amount):
            raise TransactionError("The deposit was not accepted.")
        self.__save_or_undo(lambda: account.restore_state(old_balance, old_count))
        return account

    def withdraw(self, name: str, amount_text: str) -> Account:
        """Withdraw from the named account and save."""
        account = self.__require_account(name)
        amount = validate_amount(amount_text)
        old_balance, old_count = account.get_balance(), account.get_deposit_count()
        if not account.withdraw(amount):
            if isinstance(account, SavingAccount):
                raise TransactionError(
                    f"Withdrawal refused: a saving account must keep at least "
                    f"${SavingAccount.MINIMUM:.2f}.")
            raise TransactionError("Withdrawal refused: not enough money in the account.")
        self.__save_or_undo(lambda: account.restore_state(old_balance, old_count))
        return account

    def delete_account(self, name: str) -> None:
        """Close the named account and save."""
        account = self.__require_account(name)
        self.__bank.remove_account(name)
        self.__save_or_undo(lambda: self.__bank.add_account(account))

    def __require_account(self, name: str) -> Account:
        """Return the named account or raise BankError."""
        account = self.__bank.find_account(name)
        if account is None:
            raise BankError("Please select an account first.")
        return account

    def __save_or_undo(self, undo) -> None:
        """Save accounts; if saving fails, undo the change and re-raise."""
        try:
            self.__storage.save_accounts(self.__bank.get_accounts())
        except StorageError:
            undo()
            raise
