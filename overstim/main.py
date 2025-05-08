#  OverStim - Controls sex toys based on the game Overwatch 2
#  Copyright (C) 2023-2025 cryo-es
#  Copyright (C) 2024-2025 Pharmercy69 <pharmercy69@protonmail.ch>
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
#
#  SPDX-License-Identifier: AGPL-3.0-or-later

import logging.handlers
import os
import queue
import sys

from PySide6.QtWidgets import QApplication

from .main_window import MainWindow


def main() -> None:
    # Set up logging
    logger = logging.getLogger()
    logger.setLevel(logging.INFO)
    formatter = logging.Formatter(
        '%(asctime)s.%(msecs)d - %(levelname)s - %(module)s.%(funcName)s:%(lineno)d - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S')

    # Queue handler for logging to the user interface in a thread-safe way
    log_queue = queue.Queue()
    queue_handler = logging.handlers.QueueHandler(log_queue)
    queue_handler.setFormatter(formatter)
    logger.addHandler(queue_handler)

    # Stream handler for logging to console
    stream_handler = logging.StreamHandler()
    stream_handler.setFormatter(formatter)
    logger.addHandler(stream_handler)

    # File handler to create a log file
    if not os.path.exists('logs'):
        os.mkdir('logs')
    file_handler = logging.handlers.TimedRotatingFileHandler(
        os.path.join('logs', 'OverStim_Log.txt'), when='d', interval=1, backupCount=3)
    file_handler.setFormatter(formatter)
    file_handler.namer = lambda default_name: default_name + '.txt'  # ensure that old log files keep the file extension
    logger.addHandler(file_handler)

    # Start application
    app = QApplication(sys.argv)
    main_window = MainWindow(log_queue)
    main_window.show()
    sys.exit(app.exec())


if __name__ == '__main__':
    main()
