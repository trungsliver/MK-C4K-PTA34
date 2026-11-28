import re
import sys
from pathlib import Path
from random import randint
from typing import Type

from PyQt6 import uic
from PyQt6.QtCore import QDate
from PyQt6.QtWidgets import QApplication, QMainWindow, QMessageBox


PROJECT_DIR = Path(__file__).resolve().parent
UI_DIR = PROJECT_DIR / "ui"

# Accounts are kept in memory for the lifetime of the application.
users: list[dict[str, str]] = []
EMAIL_PATTERN = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
PASSWORD_PATTERN = re.compile(r"^(?=.*[a-z])(?=.*[A-Z])(?=.*\d).{6,}$")


class AppController:
    """Owns the active page and handles navigation between windows."""

    def __init__(self) -> None:
        self.window: QMainWindow | None = None

    def show_window(self, window_type: Type[QMainWindow]) -> None:
        if self.window is not None:
            self.window.close()
        self.window = window_type(self)
        self.window.show()

    def start(self) -> None:
        self.show_window(SignupWindow)


class SignupWindow(QMainWindow):
    def __init__(self, controller: AppController) -> None:
        super().__init__()
        self.controller = controller
        uic.loadUi(str(UI_DIR / "signup.ui"), self)
        self.dateEdit_dob.setMaximumDate(QDate.currentDate().addYears(-6))
        self.dateEdit_dob.setDate(QDate.currentDate().addYears(-18))
        self.button_signup.clicked.connect(self.signup)
        self.button_login.clicked.connect(
            lambda: self.controller.show_window(LoginWindow)
        )

    def signup(self) -> None:
        username = self.input_username.text().strip()
        email = self.input_email.text().strip()
        password = self.input_password.text()
        confirm_password = self.input_confirm_password.text()
        date_of_birth = self.dateEdit_dob.date()
        gender = self.combo_gender.currentText()

        errors: list[str] = []
        if not username or not email or not password or not confirm_password:
            errors.append("Please complete all text fields.")
        if len(username) < 3:
            errors.append("Username must contain at least 3 characters.")
        if not EMAIL_PATTERN.fullmatch(email):
            errors.append("Enter a valid email address.")
        if date_of_birth > QDate.currentDate().addYears(-6):
            errors.append("You must be at least 6 years old.")
        if gender == "Select gender":
            errors.append("Please select a gender.")
        if not PASSWORD_PATTERN.fullmatch(password):
            errors.append(
                "Password must be at least 6 characters and include "
                "uppercase, lowercase, and number characters."
            )
        if password != confirm_password:
            errors.append("Password and confirmation do not match.")
        if not self.check_terms.isChecked():
            errors.append("You must accept the Terms and Conditions.")

        email_key = email.casefold()
        username_key = username.casefold()
        if any(user["email"].casefold() == email_key for user in users):
            errors.append("An account with this email already exists.")
        if any(user["username"].casefold() == username_key for user in users):
            errors.append("This username is already taken.")

        if errors:
            QMessageBox.warning(self, "Signup failed", "\n".join(errors))
            return

        users.append(
            {
                "username": username,
                "email": email,
                "password": password,
                "date_of_birth": date_of_birth.toString("yyyy-MM-dd"),
                "gender": gender,
            }
        )
        QMessageBox.information(
            self, "Signup successful", "Your account has been created."
        )
        self.controller.show_window(LoginWindow)


class LoginWindow(QMainWindow):
    def __init__(self, controller: AppController) -> None:
        super().__init__()
        self.controller = controller
        uic.loadUi(str(UI_DIR / "login.ui"), self)
        self.button_login.clicked.connect(self.login)
        self.button_signup.clicked.connect(
            lambda: self.controller.show_window(SignupWindow)
        )

    def login(self) -> None:
        email = self.input_email.text().strip()
        password = self.input_password.text()
        if not email or not password:
            QMessageBox.warning(
                self, "Login failed", "Please enter both email and password."
            )
            return

        user = next(
            (account for account in users
             if account["email"].casefold() == email.casefold()),
            None,
        )
        if user is None:
            QMessageBox.warning(self, "Login failed", "No account uses this email.")
            return
        if user["password"] != password:
            QMessageBox.warning(self, "Login failed", "The password is incorrect.")
            return

        QMessageBox.information(
            self, "Login successful", f"Welcome, {user['username']}!"
        )
        self.controller.show_window(GameWindow)


class GameWindow(QMainWindow):
    def __init__(self, controller: AppController) -> None:
        super().__init__()
        self.controller = controller
        uic.loadUi(str(UI_DIR / "game.ui"), self)
        self.minimum = 0
        self.maximum = 100
        self.secret_number = 0
        self.guess_count = 0
        self.game_active = False

        self.button_new_game.clicked.connect(self.start_new_game)
        self.button_guess.clicked.connect(self.submit_guess)
        self.button_logout.clicked.connect(
            lambda: self.controller.show_window(LoginWindow)
        )
        self.button_signup_nav.clicked.connect(
            lambda: self.controller.show_window(SignupWindow)
        )
        self.start_new_game()

    def start_new_game(self) -> None:
        minimum_text = self.input_minimum.text().strip()
        maximum_text = self.input_maximum.text().strip()
        if not minimum_text or not maximum_text:
            QMessageBox.warning(self, "Invalid range", "Enter both Min and Max.")
            return
        try:
            minimum = int(minimum_text)
            maximum = int(maximum_text)
        except ValueError:
            QMessageBox.warning(
                self, "Invalid range", "Min and Max must be whole numbers."
            )
            return
        if minimum >= maximum:
            QMessageBox.warning(self, "Invalid range", "Min must be less than Max.")
            return

        self.minimum = minimum
        self.maximum = maximum
        self.secret_number = randint(minimum, maximum)
        self.guess_count = 0
        self.game_active = True
        self.input_guess.clear()
        self.input_guess.setEnabled(True)
        self.button_guess.setEnabled(True)
        self.label_range.setText(f"Current range: {minimum} to {maximum}")
        self.label_attempts.setText("Guesses: 0")
        self.label_result.setText("A new number is ready. Make your first guess!")
        self.input_guess.setFocus()

    def submit_guess(self) -> None:
        if not self.game_active:
            QMessageBox.information(
                self, "Game finished", "Start a new game to play again."
            )
            return

        guess_text = self.input_guess.text().strip()
        if not guess_text:
            QMessageBox.warning(self, "Invalid guess", "Enter a number to guess.")
            return
        try:
            guess = int(guess_text)
        except ValueError:
            QMessageBox.warning(
                self, "Invalid guess", "Your guess must be a whole number."
            )
            return
        if not self.minimum <= guess <= self.maximum:
            QMessageBox.warning(
                self,
                "Invalid guess",
                f"Enter a number from {self.minimum} to {self.maximum}.",
            )
            return

        self.guess_count += 1
        self.label_attempts.setText(f"Guesses: {self.guess_count}")
        if guess < self.secret_number:
            result = "Too low — the secret number is higher."
        elif guess > self.secret_number:
            result = "Too high — the secret number is lower."
        else:
            result = (
                f"You got it! The number was {self.secret_number}. "
                f"You won in {self.guess_count} guesses."
            )
            self.game_active = False
            self.input_guess.setEnabled(False)
            self.button_guess.setEnabled(False)
            QMessageBox.information(self, "You win!", result)
        self.label_result.setText(result)
        self.input_guess.clear()
        if self.game_active:
            self.input_guess.setFocus()


def main() -> None:
    app = QApplication(sys.argv)
    controller = AppController()
    controller.start()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
