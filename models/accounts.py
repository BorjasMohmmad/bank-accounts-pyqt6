"""Account classes for the bank application (improved version of Lab 09)."""


class Account:
    """A basic bank account whose balance can never be negative."""

    ACCOUNT_TYPE: str = "Checking"

    def __init__(self, name: str, balance: float = 0) -> None:
        """Create an account.

        Args:
            name: The account holder's name.
            balance: The opening balance (negative values become 0).
        """
        self.__account_name: str = name
        self.__account_balance: float = 0
        self.set_balance(balance)

    def deposit(self, amount: float) -> bool:
        """Add money to the account.

        Returns:
            True if the balance changed, False if the amount was not positive.
        """
        if amount > 0:
            self.set_balance(self.get_balance() + amount)
            return True
        return False

    def withdraw(self, amount: float) -> bool:
        """Remove money from the account.

        Returns:
            True if the balance changed, False if the amount was not positive
            or was larger than the current balance.
        """
        if 0 < amount <= self.get_balance():
            self.set_balance(self.get_balance() - amount)
            return True
        return False

    def get_balance(self) -> float:
        """Return the current balance."""
        return self.__account_balance

    def get_name(self) -> str:
        """Return the account holder's name."""
        return self.__account_name

    def set_balance(self, value: float) -> None:
        """Set the balance, replacing negative values with 0."""
        if value < 0:
            value = 0
        self.__account_balance = value

    def set_name(self, value: str) -> None:
        """Set the account holder's name."""
        self.__account_name = value

    def get_account_type(self) -> str:
        """Return a readable label for the kind of account."""
        return self.ACCOUNT_TYPE

    def get_deposit_count(self) -> int:
        """Return the number of deposits tracked by the account (0 if none)."""
        return 0

    def restore_state(self, balance: float, deposit_count: int = 0) -> None:
        """Return the account to an earlier state (used to undo a failed save)."""
        self.set_balance(balance)

    def __str__(self) -> str:
        """Return the account details as text."""
        return (f"Account name = {self.get_name()}, "
                f"Account balance = {self.get_balance():.2f}")


class SavingAccount(Account):
    """A savings account with a minimum balance and interest every 5 deposits."""

    ACCOUNT_TYPE: str = "Saving"
    MINIMUM: float = 100
    RATE: float = 0.02
    DEPOSITS_PER_INTEREST: int = 5

    def __init__(self, name: str, balance: float = MINIMUM,
                 deposit_count: int = 0) -> None:
        """Create a savings account.

        Args:
            name: The account holder's name.
            balance: Opening balance (raised to MINIMUM if lower). New
                accounts use the default; a stored balance is passed in
                when an account is loaded from the CSV file.
            deposit_count: Deposits already made (used when loading from file).
        """
        super().__init__(name, balance)
        self.__deposit_count: int = deposit_count

    def apply_interest(self) -> None:
        """Apply interest after every fifth deposit."""
        if self.__deposit_count % self.DEPOSITS_PER_INTEREST == 0:
            self.set_balance(self.get_balance() * (1 + SavingAccount.RATE))

    def deposit(self, amount: float) -> bool:
        """Deposit money, counting the deposit and applying interest if due."""
        if super().deposit(amount):
            self.__deposit_count += 1
            self.apply_interest()
            return True
        return False

    def withdraw(self, amount: float) -> bool:
        """Withdraw money without dropping below the minimum balance."""
        if self.get_balance() - amount < SavingAccount.MINIMUM:
            return False
        return super().withdraw(amount)

    def set_balance(self, value: float) -> None:
        """Set the balance, raising values below MINIMUM up to MINIMUM."""
        if value < SavingAccount.MINIMUM:
            value = SavingAccount.MINIMUM
        super().set_balance(value)

    def get_deposit_count(self) -> int:
        """Return the number of successful deposits."""
        return self.__deposit_count

    def restore_state(self, balance: float, deposit_count: int = 0) -> None:
        """Return the account to an earlier balance and deposit count."""
        super().restore_state(balance, deposit_count)
        self.__deposit_count = deposit_count

    def __str__(self) -> str:
        """Return the account details with a SAVING ACCOUNT prefix."""
        return "SAVING ACCOUNT: " + super().__str__()
