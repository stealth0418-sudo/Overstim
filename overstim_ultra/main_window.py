import asyncio
import configparser
import logging
import os

from PySide6.QtCore import QObject, Signal, QThread
from PySide6.QtGui import QCloseEvent
from PySide6.QtWidgets import (
    QMainWindow, QPushButton, QDialogButtonBox, QVBoxLayout, QWidget, QGroupBox, QGridLayout, QRadioButton,
    QButtonGroup, QComboBox, QLabel, QTextEdit)

from controller import Controller


class QtHandler(logging.Handler):
    def __init__(self, text_edit: QTextEdit):
        super().__init__()
        self.text_edit = text_edit

    def emit(self, record) -> None:
        log_entry = self.format(record)
        self.text_edit.append(log_entry)
        self.text_edit.ensureCursorVisible()


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()

        # INITIALIZE CONFIGURATION #####################################################################################

        config_parser = configparser.ConfigParser()
        config_parser.read(os.path.join(os.path.dirname(os.path.dirname(__file__)), "config.ini"))
        self.config = config_parser["OverStim"]

        # INITIALIZE USER INTERFACE ####################################################################################

        # Log window
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)

        # Hero selection box
        self.hero_auto_button = QRadioButton("Auto-detect:")
        self.hero_auto_button.click()
        self.hero_select_button = QRadioButton("Select from list:")
        self.hero_button_group = QButtonGroup()
        self.hero_button_group.addButton(self.hero_auto_button, id=1)
        self.hero_button_group.addButton(self.hero_select_button, id=2)
        self.hero_button_group.idClicked.connect(self.slot_hero_button_group)
        self.hero_select_combo = QComboBox()
        self.hero_select_combo.addItems(
            ["Baptiste", "Brigitte", "Juno", "Kiriko", "Lucio", "Mercy", "Zenyatta", "Other"])
        self.hero_select_combo.currentTextChanged.connect(self.slot_hero_select_combo)
        self.hero_auto_label = QLabel("No hero detected yet")
        hero_layout = QGridLayout()
        hero_layout.addWidget(self.hero_auto_button, 0, 0)
        hero_layout.addWidget(self.hero_auto_label, 0, 1)
        hero_layout.addWidget(self.hero_select_button, 1, 0)
        hero_layout.addWidget(self.hero_select_combo, 1, 1)
        self.hero_box = QGroupBox("Playing hero")
        self.hero_box.setLayout(hero_layout)

        # Program status
        self.status_devices_connected = QLabel("0")
        self.status_current_intensity = QLabel("0%")
        self.status_program = QLabel("INTIFACE ERROR")
        status_layout = QGridLayout()
        status_layout.addWidget(QLabel("Devices connected:"), 0, 0)
        status_layout.addWidget(self.status_devices_connected, 0, 1)
        status_layout.addWidget(QLabel("Current intensity:"), 1, 0)
        status_layout.addWidget(self.status_current_intensity, 1, 1)
        status_layout.addWidget(QLabel("Program status:"), 2, 0)
        status_layout.addWidget(self.status_program, 2, 1)
        self.status_box = QGroupBox("Status")
        self.status_box.setLayout(status_layout)

        # Start and Stop buttons
        self.control_start_button = QPushButton("Start")
        self.control_start_button.clicked.connect(self.slot_control_start_button)
        self.control_stop_button = QPushButton("Stop")
        self.control_stop_button.clicked.connect(self.slot_control_stop_button)
        self.control_stop_button.setEnabled(False)
        self.control_button_box = QDialogButtonBox()
        self.control_button_box.addButton(self.control_start_button, QDialogButtonBox.ActionRole)
        self.control_button_box.addButton(self.control_stop_button, QDialogButtonBox.ActionRole)

        # Widget layout
        central_layout = QVBoxLayout()
        central_layout.addWidget(self.log_text)
        central_layout.addWidget(self.hero_box)
        central_layout.addWidget(self.status_box)
        central_layout.addWidget(self.control_button_box)
        central_widget = QWidget()
        central_widget.setLayout(central_layout)
        self.setCentralWidget(central_widget)
        self.setWindowTitle("OverStim Ultra")

        # SET UP LOGGING ###############################################################################################

        formatter = logging.Formatter(
            '%(asctime)s,%(msecs)d - %(levelname)s - %(module)s.%(funcName)s:%(lineno)d - %(message)s',
            datefmt='%H:%M:%S')
        qt_handler = QtHandler(self.log_text)
        qt_handler.setFormatter(formatter)
        stream_handler = logging.StreamHandler()
        stream_handler.setFormatter(formatter)
        logger = logging.getLogger()
        logger.setLevel(logging.DEBUG)
        logger.addHandler(qt_handler)
        logger.addHandler(stream_handler)

        # INITIALIZE PROGRAM CONTROLLER ################################################################################

        self.controller_thread: QThread | None = None
        self.controller_worker: ControllerWorker | None = None

    def closeEvent(
            self,
            event: QCloseEvent,
    ) -> None:
        self.slot_control_stop_button()
        super().closeEvent(event)

    def slot_hero_button_group(self, id_: int) -> None:
        if self.state_tracker_thread is not None:
            if id_ == 1:
                self.state_tracker_thread.ost.hero_auto_detect = True
            elif id_ == 2:
                self.state_tracker_thread.ost.hero_auto_detect = False

    def slot_hero_select_combo(self, hero_name: str) -> None:
        if self.state_tracker_thread is not None:
            self.state_tracker_thread.ost.switch_hero(hero_name)

    def slot_control_start_button(self) -> None:
        # Update start and stop buttons
        self.control_start_button.setEnabled(False)
        self.control_stop_button.setEnabled(True)
        # Start the controller thread
        assert self.controller_thread is None
        assert self.controller_worker is None
        self.controller_thread = QThread()
        self.controller_worker = ControllerWorker(self.config)
        self.controller_worker.moveToThread(self.controller_thread)
        self.controller_thread.started.connect(self.controller_worker.run)
        self.controller_worker.finished.connect(self.controller_worker.deleteLater)
        self.controller_worker.finished.connect(self.controller_worker.deleteLater)
        self.controller_worker.finished.connect(self.slot_run_overstim_callback)
        self.controller_thread.start()
        # Log start
        logging.info("OverStim is started.")

    def slot_run_overstim_callback(self) -> None:
        self.controller_thread.quit()
        self.controller_thread.wait()
        self.controller_worker = None
        self.controller_thread = None
        self.control_start_button.setEnabled(True)
        self.control_stop_button.setEnabled(False)
        logging.info("OverStim is stopped.")

    def slot_control_stop_button(self) -> None:
        logging.info("Waiting for shutdown ...")
        self.control_stop_button.setEnabled(False)
        if self.controller_worker is not None:
            self.controller_worker.controller.shutdown_request = True


class ControllerWorker(QObject):
    finished = Signal()

    def __init__(
            self,
            config: configparser.SectionProxy,
    ) -> None:
        super().__init__()
        self.controller = Controller(config)

    async def async_task(self) -> None:
        try:
            await self.controller.run()
        except Exception as e:
            logging.critical(f'{type(e).__name__}: {e}')
        self.finished.emit()

    def run(self) -> None:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.run_until_complete(self.async_task())
        loop.close()
