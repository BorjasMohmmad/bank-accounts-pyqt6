"""Unit tests for the models, storage, and controller (run: python -m unittest)."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from controllers.bank_controller import BankController
from models.accounts import Account, SavingAccount
from models.errors import BankError, StorageError, TransactionError, ValidationError
from models.validation import validate_amount, validate_name
from storage.account_storage import AccountStorage


class AccountTests(unittest.TestCase):
    """Checks the original Lab 09 behaviour."""

    def test_lab_09_sequence(self) -> None:
        """Reproduces the numbers in the Lab 09 main.py comments."""
        a2 = SavingAccount("Jane")
        a2.deposit(-20.5); a2.deposit(0); a2.deposit(50); a2.withdraw(10)
        self.assertEqual(f"{a2.get_balance():.2f}", "140.00")
        for amount in (50, 10.5, 5, 100):
            a2.deposit(amount)
        self.assertEqual(f"{a2.get_balance():.2f}", "311.61")
        self.assertFalse(a2.withdraw(212))
        self.assertTrue(a2.withdraw(211.61))
        self.assertEqual(f"{a2.get_balance():.2f}", "100.00")

    def test_negative_opening_balance(self) -> None:
        """A negative opening balance becomes 0."""
        self.assertEqual(Account("Tim", -300).get_balance(), 0)


class ValidationTests(unittest.TestCase):
    """Checks keyboard input validation."""

    def test_bad_amounts(self) -> None:
        """Blank, letters, zero, negative, nan are all refused."""
        for text in ("", "abc", "0", "-5", "nan", "inf", "1e12"):
            with self.assertRaises(ValidationError):
                validate_amount(text)

    def test_good_amount(self) -> None:
        """Dollar signs and extra decimals are handled."""
        self.assertEqual(validate_amount("$12.345"), 12.35)

    def test_bad_names(self) -> None:
        """Blank names and names with digits are refused."""
        for text in ("", "   ", "R2D2", "a,b"):
            with self.assertRaises(ValidationError):
                validate_name(text)


class ControllerTests(unittest.TestCase):
    """Checks the controller together with CSV storage."""

    def setUp(self) -> None:
        """Create a controller that saves into a temporary folder."""
        self.folder = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.folder.name, "accounts.csv")
        self.controller = BankController.from_storage(AccountStorage(self.path))

    def tearDown(self) -> None:
        """Delete the temporary folder."""
        self.folder.cleanup()

    def test_save_and_reload(self) -> None:
        """Accounts, balances and deposit counts survive a restart."""
        self.controller.create_account("John", "Checking", "20")
        self.controller.create_account("Jane", "Saving", "")
        self.controller.deposit("Jane", "50")
        reloaded = BankController.from_storage(AccountStorage(self.path))
        names = {a.get_name(): a for a in reloaded.get_accounts()}
        self.assertEqual(names["John"].get_balance(), 20)
        self.assertEqual(names["Jane"].get_balance(), 150)
        self.assertEqual(names["Jane"].get_deposit_count(), 1)

    def test_duplicate_and_refused_withdrawals(self) -> None:
        """Duplicate names and overdrafts raise errors."""
        self.controller.create_account("John", "Checking", "20")
        with self.assertRaises(BankError):
            self.controller.create_account("john", "Checking", "")
        with self.assertRaises(TransactionError):
            self.controller.withdraw("John", "30")

    def test_failed_save_is_undone(self) -> None:
        """If the file cannot be saved the change is rolled back."""
        self.controller.create_account("John", "Checking", "20")
        bad = BankController(self.controller._BankController__bank,
                             AccountStorage(os.path.join(self.path, "x", "a.csv")))
        with self.assertRaises(StorageError):
            bad.deposit("John", "5")
        self.assertEqual(bad.get_accounts()[0].get_balance(), 20)

    def test_corrupt_file(self) -> None:
        """A damaged CSV raises StorageError."""
        with open(self.path, "w") as f:
            f.write("name,type,balance,deposit_count\nBob,Checking,abc,0\n")
        with self.assertRaises(StorageError):
            AccountStorage(self.path).load_accounts()


if __name__ == "__main__":
    unittest.main()
