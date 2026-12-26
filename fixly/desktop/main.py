import sys
from PySide6.QtWidgets import QApplication
import qdarkstyle

from shared.database import init_db
from desktop.login_dialog import LoginDialog
from desktop.main_window import MainWindow


def main():
    init_db()
    app = QApplication(sys.argv)
    app.setStyleSheet(qdarkstyle.load_stylesheet(qt_api="pyside6"))

    login = LoginDialog()
    if login.exec():
        window = MainWindow(login.operator)
        window.show()
        sys.exit(app.exec())


if __name__ == "__main__":
    main()
