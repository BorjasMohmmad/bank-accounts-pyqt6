"""The main window, loaded from the Qt Designer file main_window.ui."""
import os

from PyQt6 import uic
from PyQt6.QtWidgets import (QMainWindow, QMessageBox, QTableWidgetItem)

from controllers.bank_controller import BankController
from models.accounts import SavingAccount
from models.errors import BankError

UI_FILE: str = os.path.join(os.path.dirname(__file__), "main_window.ui")
TABLE_HEADERS: list[str] = ["Name", "Type", "Balance", "Deposits"]


class MainWindow(QMainWindow):
    """Shows the accounts and passes button clicks to the controller."""

    def __init__(self, controller: BankController) -> None:
        """Load the .ui file, fill the widgets, and connect the buttons."""
        super().__init__()
        uic.loadUi(UI_FILE, self)
        self.__controller: BankController = controller

        self.typeCombo.addItems(BankController.ACCOUNT_TYPES)
        self.accountsTable.setColumnCount(len(TABLE_HEADERS))
        self.accountsTable.setHorizontalHeaderLabels(TABLE_HEADERS)
        self.accountsTable.horizontalHeader().setStretchLastSection(True)
        self.accountsTable.setColumnWidth(0, 220)

        self.createButton.clicked.connect(self.__on_create)
        self.depositButton.clicked.connect(self.__on_deposit)
        self.withdrawButton.clicked.connect(self.__on_withdraw)
        self.deleteButton.clicked.connect(self.__on_delete)
        self.typeCombo.currentTextChanged.connect(self.__on_type_changed)

        self.__on_type_changed(self.typeCombo.currentText())
        self.__refresh()

    def __on_type_changed(self, account_type: str) -> None:
        """Saving accounts always open with the minimum, so lock the field."""
        is_saving = account_type == SavingAccount.ACCOUNT_TYPE
        self.openingInput.setEnabled(not is_saving)
        if is_saving:
            self.openingInput.setText(f"{SavingAccount.MINIMUM:.2f}")
        else:
            self.openingInput.clear()

    def __on_create(self) -> None:
        """Open a new account from the form fields."""
        def action() -> str:
            account = self.__controller.create_account(
                self.nameInput.text(), self.typeCombo.currentText(),
                self.openingInput.text())
            self.nameInput.clear()
            return f"Opened account for {account.get_name()}."
        self.__run(action)

    def __on_deposit(self) -> None:
        """Deposit the typed amount into the selected account."""
        def action() -> str:
            account = self.__controller.deposit(self.__selected_name(), self.amountInput.text())
            self.amountInput.clear()
            return f"Deposit successful. New balance: ${account.get_balance():.2f}"
        self.__run(action)

    def __on_withdraw(self) -> None:
        """Withdraw the typed amount from the selected account."""
        def action() -> str:
            account = self.__controller.withdraw(self.__selected_name(), self.amountInput.text())
            self.amountInput.clear()
            return f"Withdrawal successful. New balance: ${account.get_balance():.2f}"
        self.__run(action)

    def __on_delete(self) -> None:
        """Close the selected account after asking for confirmation."""
        name = self.__selected_name()
        if not name:
            self.__show_error("Please select an account first.")
            return
        answer = QMessageBox.question(self, "Close account", f"Close the account for {name}?")
        if answer == QMessageBox.StandardButton.Yes:
            self.__run(lambda: (self.__controller.delete_account(name),
                                f"Closed the account for {name}.")[1])

    def __run(self, action) -> None:
        """Run an action, show its message, and handle any BankError."""
        try:
            message = action()
        except BankError as error:
            self.__show_error(str(error))
            return
        self.statusLabel.setStyleSheet("color: green;")
        self.statusLabel.setText(message)
        self.__refresh()

    def __selected_name(self) -> str:
        """Return the name in the selected table row ('' if none)."""
        row = self.accountsTable.currentRow()
        if row < 0:
            return ""
        return self.accountsTable.item(row, 0).text()

    def __show_error(self, message: str) -> None:
        """Show an error in red under the table."""
        self.statusLabel.setStyleSheet("color: red;")
        self.statusLabel.setText(message)

    def __refresh(self) -> None:
        """Redraw the table and the bank total."""
        accounts = self.__controller.get_accounts()
        self.accountsTable.setRowCount(len(accounts))
        for row, account in enumerate(accounts):
            values = [account.get_name(), account.get_account_type(),
                      f"${account.get_balance():,.2f}", str(account.get_deposit_count())]
            for column, value in enumerate(values):
                self.accountsTable.setItem(row, column, QTableWidgetItem(value))
        self.totalLabel.setText(f"Total at the bank: ${self.__controller.get_total():,.2f}")
