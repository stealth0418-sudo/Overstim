import asyncio
import configparser
import logging
import os

from PySide6.QtGui import QCloseEvent
from PySide6.QtWidgets import (
    QMainWindow, QPushButton, QDialogButtonBox, QVBoxLayout, QWidget, QGroupBox, QGridLayout, QRadioButton,
    QButtonGroup, QComboBox, QLabel, QTextEdit)

from main_async import Controller


class QtHandler(logging.Handler):
    def __init__(self, text_edit: QTextEdit):
        super().__init__()
        self.text_edit = text_edit

    def emit(self, record) -> None:
        log_entry = self.format(record)
        self.text_edit.append(log_entry)


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()

        # INITIALIZE CONFIGURATION #####################################################################################

        self.config = configparser.ConfigParser()
        self.config.read(os.path.join(os.path.dirname(os.path.dirname(__file__)), "config.ini"))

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

        self.controller = Controller(self.config)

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
        self.control_start_button.setEnabled(False)
        self.control_stop_button.setEnabled(True)
        task = asyncio.ensure_future(self.controller.run())
        task.add_done_callback(self.slot_run_overstim_callback)
        logging.info("OverStim is started.")

    def slot_run_overstim_callback(
            self,
            task: asyncio.Task,
    ) -> None:
        try:
            task.result()
        except Exception as e:
            logging.critical(f"OverStim stopped with {type(e).__name__}: {e}")
        else:
            logging.info("OverStim is stopped.")
        self.control_start_button.setEnabled(True)
        self.control_stop_button.setEnabled(False)

    def slot_control_stop_button(self) -> None:
        logging.info("Waiting for shutdown ...")
        self.control_stop_button.setEnabled(False)
        self.controller.shutdown_request = True
