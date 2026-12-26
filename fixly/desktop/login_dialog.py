from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QLabel, QLineEdit, QPushButton, QMessageBox
)
from shared.database import SessionLocal
from shared.models import Operator
from shared.security import verify_password


class LoginDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Fixly — Operator Login")
        self.setFixedSize(360, 220)
        self.operator = None

        layout = QVBoxLayout(self)

        title = QLabel("Fixly Agency Desk")
        title.setStyleSheet("font-size: 18px; font-weight: bold;")
        layout.addWidget(title)

        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Username (default: admin)")
        layout.addWidget(self.username_input)

        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Password (default: admin123)")
        self.password_input.setEchoMode(QLineEdit.Password)
        layout.addWidget(self.password_input)

        login_btn = QPushButton("Sign In")
        login_btn.clicked.connect(self.handle_login)
        layout.addWidget(login_btn)

    def handle_login(self):
        username = self.username_input.text().strip()
        password = self.password_input.text()
        if not username or not password:
            QMessageBox.warning(self, "Validation", "Enter both username and password.")
            return

        db = SessionLocal()
        try:
            op = db.query(Operator).filter(Operator.username == username).first()
            if op and verify_password(password, op.password_hash):
                self.operator = op
                self.accept()
            else:
                QMessageBox.critical(self, "Access Denied", "Invalid username or password.")
        finally:
            db.close()
