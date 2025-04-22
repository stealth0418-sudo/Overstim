#  OverStim Ultra - Controls sex toys based on the game Overwatch 2
#  Copyright (C) 2023-2025 cryo-es (also known as Xylopolis)
#  Copyright (C) 2024-2025 Pharmercy (also known as Pharmercy69)
#
#  This program is free software: you can redistribute it and/or modify
#  it under the terms of the GNU Affero General Public License as
#  published by the Free Software Foundation, either version 3 of the
#  License, or (at your option) any later version.
#
#  This program is distributed in the hope that it will be useful,
#  but WITHOUT ANY WARRANTY; without even the implied warranty of
#  MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#  GNU Affero General Public License for more details.
#
#  You should have received a copy of the GNU Affero General Public License
#  along with this program.  If not, see <https://www.gnu.org/licenses/>.

import logging.handlers
import queue
import sys

from PySide6.QtWidgets import QApplication

from main_window import MainWindow


if __name__ == "__main__":

    # Set up logging messages into a queue, so they can be displayed in the userinterface in a thread-safe way
    log_queue = queue.Queue()
    formatter = logging.Formatter(
        '%(asctime)s.%(msecs)d - %(levelname)s - %(module)s.%(funcName)s:%(lineno)d - %(message)s',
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
