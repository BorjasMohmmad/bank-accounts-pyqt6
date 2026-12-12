# Bank Customer Accounts (Project 1 – improved Lab 09)

PyQt6 + Qt Designer app for managing bank customers' checking and saving accounts.

- `models/` – `Account`, `SavingAccount` (Lab 09 logic), `Bank`, validation, custom errors
- `storage/` – CSV saving/loading (`data/accounts.csv`)
- `controllers/` – applies user actions, saves, undoes changes if saving fails
- `views/` – `main_window.ui` (Qt Designer) + `main_window.py`

Added beyond Lab 09: GUI, CSV storage, bank total display, open/close accounts, input validation, exception handling, unit tests.

Run: `pip install PyQt6` then `python main.py`. Tests: `python -m unittest discover -s tests`.

AI disclosure: parts of this code were generated with AI assistance (Claude) and reviewed by the student.
