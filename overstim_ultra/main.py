import sys
import threading

from PySide6.QtWidgets import QApplication

from controller import Controller
from main_window import MainWindow

if __name__ == "__main__":
    controller = Controller()
    controller_thread = threading.Thread(target=controller.run)
    controller_thread.start()

    app = QApplication(sys.argv)

    main_window = MainWindow(controller)
    main_window.show()

    sys.exit(app.exec())
