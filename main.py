"""Entry point for the Bank Customer Accounts application."""
import os
import sys

from PyQt6.QtWidgets import QApplication, QMessageBox

from controllers.bank_controller import BankController
from models.bank import Bank
from models.errors import StorageError
from storage.account_storage import AccountStorage
from views.main_window import MainWindow

DATA_FILE: str = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "accounts.csv")


def main() -> None:
    """Load saved accounts and open the main window."""
    app = QApplication(sys.argv)
    storage = AccountStorage(DATA_FILE)
    try:
        controller = BankController.from_storage(storage)
    except StorageError as error:
        QMessageBox.warning(None, "Could not load accounts",
                            f"{error}\n\nStarting with an empty bank.")
        controller = BankController(Bank(), storage)
    window = MainWindow(controller)
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
