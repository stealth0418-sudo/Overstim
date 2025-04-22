import logging.handlers
import queue
import sys

from PySide6.QtWidgets import QApplication

from main_window import MainWindow


if __name__ == "__main__":

    # Set up logging messages into a queue, so they can be displayed in the userinterface in a thread-safe way
    log_queue = queue.Queue()
    formatter = logging.Formatter(
        '%(asctime)s,%(msecs)d - %(levelname)s - %(module)s.%(funcName)s:%(lineno)d - %(message)s',
        datefmt='%H:%M:%S')
    queue_handler = logging.handlers.QueueHandler(log_queue)
    queue_handler.setFormatter(formatter)
    stream_handler = logging.StreamHandler()
    stream_handler.setFormatter(formatter)
    logger = logging.getLogger()
    logger.setLevel(logging.INFO)
    logger.addHandler(queue_handler)
    logger.addHandler(stream_handler)

    # Start application
    app = QApplication(sys.argv)
    main_window = MainWindow(log_queue)
    main_window.show()
    sys.exit(app.exec())
