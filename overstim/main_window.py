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

import asyncio
import collections
import functools
import logging
import os
import queue

from PySide6.QtCore import QThread, Signal, QTimer, Qt, QSettings
from PySide6.QtGui import QCloseEvent, QPixmap, QIcon
from PySide6.QtWidgets import (
    QMainWindow, QPushButton, QHBoxLayout, QVBoxLayout, QWidget, QGroupBox, QGridLayout, QComboBox, QLabel, QTextEdit,
    QDialog, QMessageBox, QProgressBar, QTreeWidget, QTreeWidgetItem, QLineEdit, QSpinBox,
    QDoubleSpinBox, QAbstractItemView, QHeaderView)
from pynput import keyboard

from .controller import Controller
from .heroes import Hero2
from .triggers import Trigger, TRIGGERS_CONDITIONAL, hero_triggers, Response, ResponseType, Pattern, Vibration
from .utils import ConfigReader, format_enum


class MainWindow(QMainWindow):
    DATA_HERO = 0
    DATA_TRIGGER = 1

    def __init__(self, version: str, path: str, path_assets: str, path_log: str,
                 log_queue: queue.Queue[logging.LogRecord | None]) -> None:
        super().__init__()
        self.version = version
        self.path = path
        self.path_assets = path_assets
        self.path_log = path_log

        # INITIALIZE SETTINGS ##########################################################################################

        self.settings = QSettings("OverStim", "OverStim")

        # INITIALIZE USER INTERFACE ####################################################################################

        # Log window
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)

        # Trigger and pattern box
        self.trigger_tree = QTreeWidget()
        self.trigger_tree.setHeaderLabels(["Hero / Trigger", "Vibe", "Duration", "Active"])
        for hero in Hero2:
            item = QTreeWidgetItem([format_enum(hero)])
            item.setData(0, Qt.UserRole + self.DATA_HERO, hero)
            for trigger in hero_triggers(hero):
                response = self.get_settings_response(hero, trigger)
                enabled = self.get_settings_enabled(hero, trigger)
                child = QTreeWidgetItem([format_enum(trigger)])
                child.setData(0, Qt.UserRole + self.DATA_HERO, hero)
                child.setData(0, Qt.UserRole + self.DATA_TRIGGER, trigger)
                child.setData(1, Qt.UserRole, response)
                child.setCheckState(1, Qt.Checked if enabled else Qt.Unchecked)
                item.addChild(child)
            self.trigger_tree.addTopLevelItem(item)
        self.trigger_tree.expandAll()
        self.trigger_tree.header().setSectionResizeMode(QHeaderView.ResizeToContents)
        self.trigger_tree.itemChanged.connect(self.slot_trigger_changed)
        self.trigger_tree.itemDoubleClicked.connect(self.slot_trigger_double_click)
        self.update_trigger_table()

        # Hero selection box
        hero_select_items = ["Auto-detect hero"]
        hero_select_items.extend(format_enum(hero) for hero in Hero2)
        self.hero_select_combo = QComboBox()
        self.hero_select_combo.addItems(hero_select_items)
        self.hero_select_combo.currentIndexChanged.connect(self.update_controller)
        self.hero_status_label = QLabel("Active hero:")
        self.hero_status = QLabel()
        hero_layout = QGridLayout()
        hero_layout.addWidget(self.hero_select_combo, 0, 0, 1, 2)
        hero_layout.addWidget(self.hero_status_label, 1, 0)
        hero_layout.addWidget(self.hero_status, 1, 1)
        self.hero_box = QGroupBox("Playing hero")
        self.hero_box.setLayout(hero_layout)

        # Program status
        self.status_devices_connected = QLabel()
        self.status_current_intensity = QLabel()
        self.status_program = QLabel()
        status_layout = QGridLayout()
        status_layout.addWidget(QLabel("Devices connected:"), 0, 0)
        status_layout.addWidget(self.status_devices_connected, 0, 1)
        status_layout.addWidget(QLabel("Current intensity:"), 1, 0)
        status_layout.addWidget(self.status_current_intensity, 1, 1)
        status_layout.addWidget(QLabel("Program status:"), 2, 0)
        status_layout.addWidget(self.status_program, 2, 1)
        self.status_box = QGroupBox("Status")
        self.status_box.setLayout(status_layout)

        # Vibration progress bar
        self.vibe_intensity = QProgressBar()
        self.vibe_intensity.setRange(0, 1000)

        # Start and Stop buttons
        self.control_about_button = QPushButton("About")
        self.control_about_button.clicked.connect(self.slot_about_dialog)
        self.control_options_button = QPushButton("Options")
        self.control_options_button.clicked.connect(self.slot_options_button)
        self.control_log_button = QPushButton("Log")
        self.control_log_button.clicked.connect(functools.partial(os.startfile, self.path_log))
        self.control_start_button = QPushButton("Start")
        self.control_start_button.clicked.connect(self.slot_control_start_button)
        self.control_stop_button = QPushButton("Stop")
        self.control_stop_button.clicked.connect(self.slot_control_stop_button)
        self.control_stop_button.setEnabled(False)
        control_layout = QHBoxLayout()
        control_layout.setContentsMargins(0, 0, 0, 0)
        control_layout.addWidget(self.control_about_button)
        control_layout.addWidget(self.control_options_button)
        control_layout.addWidget(self.control_log_button)
        control_layout.addStretch()
        control_layout.addWidget(self.control_start_button)
        control_layout.addWidget(self.control_stop_button)
        self.control_buttons = QWidget()
        self.control_buttons.setLayout(control_layout)

        # Widget layout
        central_layout = QVBoxLayout()
        central_layout.addWidget(self.log_text)
        central_layout.addWidget(self.trigger_tree)
        central_layout.addWidget(self.hero_box)
        central_layout.addWidget(self.status_box)
        central_layout.addWidget(self.vibe_intensity)
        central_layout.addWidget(self.control_buttons)
        central_widget = QWidget()
        central_widget.setLayout(central_layout)
        self.setCentralWidget(central_widget)
        self.setWindowTitle("OverStim")
        self.setWindowIcon(QIcon(os.path.join(self.path_assets, "icon.ico")))

        # INITIALIZE PROGRAM CONTROLLER ################################################################################

        # Read the config file
        path_config = os.path.join(self.path, "config.ini")
        path_config_default = os.path.join(self.path, "config_default.ini")
        self.config = ConfigReader(path_config, path_config_default)
        if self.config.exception is not None:
            QMessageBox.critical(
                self, "Invalid config file",
                "Your config file contains an error, so OverStim will now launch with default options instead.\n\n"
                f"The error:\n{self.config.exception}\n\n"
                f"Your config.ini:\n{path_config}\n\n"
                f"Original config.ini for comparison:\n{path_config_default}")

        # Controller thread to perform main program functions
        self.controller_thread: ControllerThread | None = None

        # Log thread to monitor the log queue and update the log text field
        self.log_thread = LogThread(log_queue)
        self.log_thread.signal_new_entry.connect(self.slot_new_log_entry)
        self.log_thread.start()

        # Start UI updates
        self.ui_update_timer = QTimer()
        self.ui_update_timer.timeout.connect(self.update_ui)
        self.ui_update_timer.setInterval(500)
        self.ui_update_timer.start(500)

        # Close the application after the controller thread is stopped
        self.stop_request = False

        # Set up global keyboard hotkey using pynput for emergency stops
        self.pynput_hotkey = keyboard.HotKey(
            keys=keyboard.HotKey.parse(self.config.EMERGENCY_STOP_KEY_COMBO),
            on_activate=self.pynput_on_activate)
        self.pynput_listener = keyboard.Listener(
            on_press=self.pynput_for_canonical(self.pynput_hotkey.press),
            on_release=self.pynput_for_canonical(self.pynput_hotkey.release))
        self.pynput_listener.start()

    def pynput_for_canonical(self, f):
        return lambda k: f(self.pynput_listener.canonical(k))

    def pynput_on_activate(self) -> None:
        logging.info("Global hotkey for emergency stop activated")
        self.stop_request = True

    def closeEvent(self, event: QCloseEvent) -> None:
        if self.controller_thread is not None:
            self.stop_request = True
            self.slot_control_stop_button()
            event.ignore()
            return
        self.log_thread.stop()
        self.log_thread.quit()
        self.log_thread.wait()
        self.pynput_listener.stop()
        event.accept()

    def get_settings_response(self, hero: Hero2, trigger: Trigger) -> Response:
        key = f"{hero.name}/{trigger.name}/response"
        response = Response(type=ResponseType.CONSTANT, constant=0.1, constant_duration=1.0,
                            pattern=Pattern([Vibration(intensity=0.1, duration=1.0)]), pattern_loop=1)
        try:
            value = self.settings.value(key, type=str)
            if value:
                logging.info(f"Setting load: {key}={value}")
                response = Response.from_str(value)
        except Exception as e:
            logging.error("Failed to load setting; using default.", exc_info=e)
        return response

    def get_settings_enabled(self, hero: Hero2, trigger: Trigger) -> bool:
        key = f"{hero.name}/{trigger.name}/enabled"
        enabled = True
        try:
            value = self.settings.value(key, defaultValue=enabled, type=bool)
            logging.info(f"Setting load: {key}={value}")
            enabled = bool(value)
        except Exception as e:
            logging.error("Failed to load setting; using default.", exc_info=e)
        return enabled

    def set_settings_response(self, hero: Hero2, trigger: Trigger, response: Response) -> None:
        key = f"{hero.name}/{trigger.name}/response"
        value = str(response)
        logging.info(f"Setting update: {key}={value}")
        self.settings.setValue(key, value)

    def set_settings_enabled(self, hero: Hero2, trigger: Trigger, enabled: bool) -> None:
        key = f"{hero.name}/{trigger.name}/enabled"
        value = enabled
        logging.info(f"Setting update: {key}={value}")
        self.settings.setValue(key, value)

    def slot_trigger_changed(self, item: QTreeWidgetItem, column: int) -> None:
        if column != 1:
            return
        # Save response in settings
        hero = item.data(0, Qt.UserRole + self.DATA_HERO)
        trigger = item.data(0, Qt.UserRole + self.DATA_TRIGGER)
        response = item.data(1, Qt.UserRole)
        if hero is None or trigger is None or response is None:
            return
        self.set_settings_response(hero, trigger, response)
        # Save enabled in settings
        enabled = item.checkState(1) != Qt.Unchecked
        self.set_settings_enabled(hero, trigger, enabled)
        # Update controller
        self.update_controller()

    def slot_trigger_double_click(self, item: QTreeWidgetItem, column: int) -> None:
        # Get initial response
        hero = item.data(0, Qt.UserRole + self.DATA_HERO)
        trigger = item.data(0, Qt.UserRole + self.DATA_TRIGGER)
        response = item.data(1, Qt.UserRole)
        if hero is None or trigger is None or response is None:
            return
        # Open response edit dialog
        conditional = trigger in TRIGGERS_CONDITIONAL
        dialog = ResponseDialog(self, hero, trigger, response, conditional)
        # Save updated response
        if dialog.exec() == QDialog.Accepted:
            try:
                updated_response = dialog.get_response()
            except Exception as e:
                self.slot_crash_dialog("Invalid input.", e)
            else:
                item.setData(1, Qt.UserRole, updated_response)
        # Update trigger table
        self.update_trigger_table()

    def slot_control_start_button(self) -> None:
        if self.controller_thread is not None:
            return
        try:
            self.controller_thread = ControllerThread(self.config, self.path_assets)
        except Exception as e:
            self.slot_crash_dialog("Failed to start the controller thread.", e)
            return
        self.control_start_button.setEnabled(False)
        self.control_stop_button.setEnabled(True)
        self.controller_thread.signal_crash.connect(self.slot_crash_dialog)
        self.controller_thread.finished.connect(self.slot_controller_finished)
        self.controller_thread.start()
        # Apply current user settings
        self.update_controller()

    def slot_controller_finished(self) -> None:
        if self.controller_thread is None:
            return
        self.control_start_button.setEnabled(True)
        self.control_stop_button.setEnabled(False)
        self.controller_thread.quit()
        self.controller_thread.wait()
        self.controller_thread = None

    def slot_control_stop_button(self) -> None:
        if self.controller_thread is None:
            return
        self.control_stop_button.setEnabled(False)
        self.controller_thread.stop()

    def update_controller(self) -> None:
        if self.controller_thread is None:
            return
        # Get hero and auto-detect
        index = self.hero_select_combo.currentIndex()
        if index <= 0:
            hero_auto_detect = True
            hero = Hero2.OTHER
        else:
            hero_auto_detect = False
            hero = Hero2(index)
        # Get trigger config
        responses = collections.defaultdict(dict)
        for index in range(self.trigger_tree.topLevelItemCount()):
            item = self.trigger_tree.topLevelItem(index)
            hero_ = item.data(0, Qt.UserRole + self.DATA_HERO)
            for index_ in range(item.childCount()):
                child = item.child(index_)
                if child.checkState(1) != Qt.Unchecked:
                    trigger = child.data(0, Qt.UserRole + self.DATA_TRIGGER)
                    response = child.data(1, Qt.UserRole)
                    responses[hero_][trigger] = response
        # Update controller
        self.controller_thread.controller.update_user_settings(
            hero_auto_detect=hero_auto_detect,
            hero=hero,
            responses=responses)

    def slot_new_log_entry(self, log_record: logging.LogRecord) -> None:
        log_entry = log_record.getMessage()
        self.log_text.append(log_entry)
        self.log_text.ensureCursorVisible()

    def update_ui(self) -> None:
        # Update user interface
        current_hero = None
        new_hero = None
        if self.controller_thread is not None:
            current_hero = self.controller_thread.controller.player_state.hero.name
            hero_status = format_enum(current_hero)
            if hero_status != self.hero_status.text():
                new_hero = current_hero
            devices_connected = str(self.controller_thread.controller.state_device_count)
            current_intensity = (
                f"{self.controller_thread.controller.vibe_manager.current_intensity * 100:.0f}% current, "
                f"{self.controller_thread.controller.vibe_manager.real_intensity * 100:.0f}% real")
            program_status = "Started"
            vibe_intensity_value = self.controller_thread.controller.vibe_manager.real_intensity
            all_intensities = self.controller_thread.controller.vibe_manager.all_intensities
        else:
            hero_status = devices_connected = current_intensity = program_status = "Not started"
            vibe_intensity_value = 0.0
            all_intensities = {}
        self.hero_status.setText(hero_status)
        self.status_devices_connected.setText(devices_connected)
        self.status_current_intensity.setText(current_intensity)
        self.status_program.setText(program_status)
        self.vibe_intensity.setValue(round(vibe_intensity_value * 1000))
        # Update trigger tree
        for index in range(self.trigger_tree.topLevelItemCount()):
            item = self.trigger_tree.topLevelItem(index)
            hero = item.data(0, Qt.UserRole + self.DATA_HERO)
            # Update active triggers
            for index_ in range(item.childCount()):
                child = item.child(index_)
                if current_hero is not None and hero is current_hero:
                    trigger = child.data(0, Qt.UserRole + self.DATA_TRIGGER)
                    intensities = all_intensities[trigger]
                else:
                    intensities = []
                if not intensities:
                    intensities_str = ""
                elif len(intensities) == 1:
                    intensities_str = f"{sum(intensities) * 100:+.0f}%"
                else:
                    intensities_str = f"{sum(intensities) * 100:+.0f}% ({len(intensities)}x)"
                child.setText(3, intensities_str)
            # Automatic expand and scroll
            if new_hero is not None and hero is new_hero:
                self.trigger_tree.expandItem(item)
                self.trigger_tree.scrollToItem(item, QAbstractItemView.PositionAtTop)
        # Check for close request
        if self.stop_request:
            self.close()

    def update_trigger_table(self) -> None:
        self.trigger_tree.blockSignals(True)
        for index in range(self.trigger_tree.topLevelItemCount()):
            item = self.trigger_tree.topLevelItem(index)
            for index_ in range(item.childCount()):
                child = item.child(index_)
                trigger = child.data(0, Qt.UserRole + self.DATA_TRIGGER)
                response = child.data(1, Qt.UserRole)
                conditional = trigger in TRIGGERS_CONDITIONAL
                child.setText(1, response.vibe_str)
                child.setText(2, "" if conditional else response.duration_str)
        self.trigger_tree.blockSignals(False)

    def slot_about_dialog(self) -> None:
        about_dialog = AboutDialog(self, self.version, self.path_assets)
        about_dialog.exec()

    def slot_options_button(self) -> None:
        QMessageBox.information(
            self, "Options",
            "The configuration file will be opened. "
            "Please be sure to save it after making changes. "
            "You need to close and reopen OverStim to apply the changes.")
        try:
            os.startfile(os.path.join(self.path, "config.ini"))
        except Exception as e:
            self.slot_crash_dialog("Failed to open the config file.", e)

    def slot_crash_dialog(self, message: str, exception: BaseException) -> None:
        logging.error(message, exc_info=exception)
        error_dialog = QMessageBox(self)
        error_dialog.setIcon(QMessageBox.Icon.Critical)
        error_dialog.setWindowTitle(type(exception).__name__)
        error_dialog.setText(f"{message}\n\n{exception}")
        error_dialog.exec()


class ControllerThread(QThread):
    signal_crash = Signal(str, BaseException)

    def __init__(self, config: ConfigReader, path_assets: str) -> None:
        super().__init__()
        self.controller = Controller(config, path_assets)

    def stop(self) -> None:
        logging.info("Waiting for OverStim to stop ...")
        self.controller.stop_request = True

    def run(self) -> None:
        logging.info("OverStim is started.")
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            loop.run_until_complete(self.controller.run())
        except Exception as e:
            self.signal_crash.emit("OverStim has crashed.", e)
        finally:
            loop.close()
        logging.info("OverStim is stopped.")


class LogThread(QThread):
    signal_new_entry = Signal(logging.LogRecord)

    def __init__(self, log_queue: queue.Queue[logging.LogRecord | None]) -> None:
        super().__init__()
        self.log_queue = log_queue

    def stop(self) -> None:
        self.log_queue.put(None)

    def run(self) -> None:
        while True:
            item = self.log_queue.get()
            if item is None:
                break
            self.signal_new_entry.emit(item)
            self.log_queue.task_done()


class ResponseDialog(QDialog):
    def __init__(self, parent: QWidget, hero: Hero2, trigger: Trigger, response: Response, conditional: bool) -> None:
        super().__init__(parent)
        self.conditional = conditional
        self.setWindowTitle(f"{format_enum(hero)} / {format_enum(trigger)}")

        # Create widgets
        self.type_label = QLabel("Type:")
        self.type_combo = QComboBox()
        self.type_combo.addItems([format_enum(response_type) for response_type in ResponseType])
        self.type_combo.setCurrentIndex(response.type.value - 1)
        self.type_combo.currentIndexChanged.connect(self.hide_ui)
        self.constant_label = QLabel("Intensity:")
        self.constant_spin = QSpinBox()
        self.constant_spin.setRange(0, 100)
        self.constant_spin.setSingleStep(5)
        self.constant_spin.setSuffix("%")
        self.constant_spin.setValue(int(response.constant * 100))
        self.constant_duration_label = QLabel("Duration:")
        self.constant_duration_spin = QDoubleSpinBox()
        self.constant_duration_spin.setRange(0.0, 60.0)
        self.constant_duration_spin.setDecimals(1)
        self.constant_duration_spin.setSingleStep(1.0)
        self.constant_duration_spin.setSuffix("s")
        self.constant_duration_spin.setValue(response.constant_duration)
        self.pattern_label = QLabel("Pattern:")
        self.pattern_edit = QLineEdit(str(response.pattern))
        self.pattern_edit.setToolTip("List of intensity and duration pairs that are repeated in a loop.\n"
                                     "Example: 20% 2.5s, 65% 1s, 5% 4s\n"
                                     "Equivalent: 20 2.5, 65 1, 5 4")
        self.pattern_loop_label = QLabel("Loop count:")
        self.pattern_loop_spin = QSpinBox()
        self.pattern_loop_spin.setRange(1, 1000)
        self.pattern_loop_spin.setValue(response.pattern_loop)

        # Layout
        layout = QVBoxLayout()
        layout.addWidget(self.type_label)
        layout.addWidget(self.type_combo)
        layout.addWidget(self.constant_label)
        layout.addWidget(self.constant_spin)
        layout.addWidget(self.constant_duration_label)
        layout.addWidget(self.constant_duration_spin)
        layout.addWidget(self.pattern_label)
        layout.addWidget(self.pattern_edit)
        layout.addWidget(self.pattern_loop_label)
        layout.addWidget(self.pattern_loop_spin)

        # Buttons
        ok_button = QPushButton("OK")
        cancel_button = QPushButton("Cancel")
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        button_layout.addWidget(ok_button)
        button_layout.addWidget(cancel_button)
        layout.addLayout(button_layout)
        self.setLayout(layout)

        # Initiate UI hiding state
        self.hide_ui(self.type_combo.currentIndex())

        # Connect signals
        ok_button.clicked.connect(self.accept)
        cancel_button.clicked.connect(self.reject)

    def hide_ui(self, type_index: int) -> None:
        response_type = ResponseType(type_index + 1)
        self.constant_label.setVisible(response_type is ResponseType.CONSTANT)
        self.constant_spin.setVisible(response_type is ResponseType.CONSTANT)
        self.constant_duration_label.setVisible(response_type is ResponseType.CONSTANT and not self.conditional)
        self.constant_duration_spin.setVisible(response_type is ResponseType.CONSTANT and not self.conditional)
        self.pattern_label.setVisible(response_type is ResponseType.PATTERN)
        self.pattern_edit.setVisible(response_type is ResponseType.PATTERN)
        self.pattern_loop_label.setVisible(response_type is ResponseType.PATTERN and not self.conditional)
        self.pattern_loop_spin.setVisible(response_type is ResponseType.PATTERN and not self.conditional)
        self.adjustSize()
        self.adjustPosition(self.parentWidget())

    def get_response(self) -> Response:
        return Response(
            type=ResponseType(self.type_combo.currentIndex() + 1),
            constant=float(self.constant_spin.value()) / 100.0,
            constant_duration=self.constant_duration_spin.value(),
            pattern=Pattern.from_str(self.pattern_edit.text()),
            pattern_loop=self.pattern_loop_spin.value())


class AboutDialog(QDialog):
    PROGRAM_TEXT = """
        <p><b>OverStim {}</b><br>
        Controls sex toys based on the game Overwatch 2</p>
        
        <p>Copyright © 2023-2025 cryo-es<br>
        Copyright © 2024-2025 Pharmercy69</p>
        
        <p>To find usage instructions, contact info, a Discord invite, and the source code, visit the homepage at
        <a href="https://codeberg.org/pharmercy/OverStim">https://codeberg.org/pharmercy/OverStim</a>.</p>
        
        <p>Have fun &hearts;</p>
        """
    LICENSE_TEXT = """
        <p>This program is free software: you can redistribute it and/or modify
        it under the terms of the GNU Affero General Public License as
        published by the Free Software Foundation, either version 3 of the
        License, or (at your option) any later version.</p>
        
        <p>This program is distributed in the hope that it will be useful,
        but WITHOUT ANY WARRANTY; without even the implied warranty of
        MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
        GNU Affero General Public License for more details.</p>
        
        <p>You should have received a copy of the GNU Affero General Public License
        along with this program.  If not, see 
        <a href="https://www.gnu.org/licenses/">https://www.gnu.org/licenses/</a>.</p>
        """

    def __init__(self, parent: QWidget, version: str, path_assets: str) -> None:
        super().__init__(parent)
        path_icon = os.path.join(path_assets, "icon.ico")
        path_icon_license = os.path.join(path_assets, "agplv3-with-text-162x68.png")

        # Icon
        icon_pixmap = QPixmap(path_icon)
        icon_label = QLabel()
        icon_label.setAlignment(Qt.AlignCenter)
        icon_label.setPixmap(icon_pixmap)

        # Program Name and Version
        program_label = QLabel(self.PROGRAM_TEXT.format(version))
        program_label.setAlignment(Qt.AlignLeft | Qt.AlignTop)
        program_label.setWordWrap(True)
        program_label.setOpenExternalLinks(True)

        # License icon
        license_icon_pixmap = QPixmap(path_icon_license)
        license_icon_label = QLabel()
        license_icon_label.setAlignment(Qt.AlignCenter)
        license_icon_label.setPixmap(license_icon_pixmap)

        # Copyright and License
        license_label = QLabel(self.LICENSE_TEXT)
        license_label.setAlignment(Qt.AlignLeft | Qt.AlignTop)
        license_label.setWordWrap(True)
        license_label.setOpenExternalLinks(True)

        # Layout
        layout = QGridLayout()
        layout.addWidget(icon_label, 0, 0)
        layout.addWidget(program_label, 1, 0)
        layout.addWidget(license_icon_label, 0, 1)
        layout.addWidget(license_label, 1, 1)
        layout.setColumnStretch(0, 1)
        layout.setColumnStretch(1, 1)
        self.setLayout(layout)

        # Dialog setup
        self.setFixedSize(self.sizeHint())
        self.setWindowTitle("About OverStim")
