import sys

from PySide6 import QtAsyncio
from PySide6.QtWidgets import QApplication

from main_window import MainWindow

if __name__ == "__main__":
    app = QApplication(sys.argv)

    window = MainWindow()
    window.show()

    QtAsyncio.run()
