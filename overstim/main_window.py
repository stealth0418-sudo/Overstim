#  OverStim - Controls sex toys based on the game Overwatch
#  Copyright (C) 2023-2025 cryo-es
#  Copyright (C) 2024-2026 Pharmercy69 <pharmercy69@protonmail.ch>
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
import datetime
import functools
import logging
import os
import urllib.request

from PySide6.QtCore import QThread, Signal, QTimer, Qt, QSettings, QObject
from PySide6.QtGui import QCloseEvent, QPixmap, QIcon, QAction, QColor, QPalette
from PySide6.QtWidgets import (
    QMainWindow, QVBoxLayout, QWidget, QGridLayout, QComboBox, QLabel, QDialog, QMessageBox, QProgressBar, QTreeWidget,
    QTreeWidgetItem, QLineEdit, QSpinBox, QDoubleSpinBox, QHeaderView, QFormLayout, QCheckBox,
    QDialogButtonBox, QSizePolicy, QTabWidget, QSplitter)
from pynput import keyboard

from .computer_vision import get_monitor_list, get_gpu_list
from .controller import Controller
from . import data
from .data import get_available_games, set_current_game
from .model import Trigger, Response, ResponseType, Pattern, ControllerInfo, TriggerInfo
from .utils import Config, format_enum, CONFIG_LISTS_OF_INT

UPDATE_CHECK_VERSION_URL = "https://overstim.pharmercy.de/version.txt"
UPDATE_CHECK_DOWNLOAD_URL = "https://overstim.pharmercy.de/download"


class MainWindow(QMainWindow):
    signal_update_check = Signal(str)

    def __init__(self, version: str, path: str, path_assets: str, path_log: str) -> None:
        super().__init__()
        self.version = version
        self.path = path
        self.path_assets = path_assets
        self.path_log = path_log
        self.color_default = self.palette().color(QPalette.WindowText)
        self.color_highlight = QColor("#FE0080")
        self.current_hero: str = ""

        # INITIALIZE SETTINGS ##########################################################################################

        self.settings = QSettings("OverStim", "OverStim")
        for key in self.settings.allKeys():
            logging.debug(f"Setting load: {key} = {self.settings.value(key)!r}")
        if self.settings.value("update_check/opt_in_request", defaultValue=True, type=bool):
            self.settings.setValue("update_check/opt_in_request", False)
            result = QMessageBox.question(
                self,
                "Update Check",
                f"""
                <p>Do you allow OverStim to check for updates once a week?<br>
                You can always change your choice in the settings.</p>
                <p>It will contact the following URL:<br>
                <a href="{UPDATE_CHECK_VERSION_URL}">{UPDATE_CHECK_VERSION_URL}</a></p>
                """,
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.Yes)
            update_check_at_startup = result == QMessageBox.Yes
            self.settings.setValue("config/update_check_at_startup", update_check_at_startup)
        self.config = self.get_settings_config()
        for field in self.config._fields:
            logging.debug(f"Config load: {field} = {getattr(self.config, field)!r}")

        # Load saved game setting, default to Overwatch
        current_game = self.settings.value("current_game", defaultValue=data.DEFAULT_GAME, type=str)
        if current_game in get_available_games():
            set_current_game(current_game)
        else:
            set_current_game(data.DEFAULT_GAME)

        # INITIALIZE USER INTERFACE ####################################################################################

        # Game selection
        self.game_select_label = QLabel("Game:")
        self.game_select_combo = QComboBox()
        self.game_select_combo.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.game_select_combo.addItems(sorted(get_available_games().keys()))
        self.game_select_combo.setCurrentText(data.get_current_game_name())
        self.game_select_combo.currentTextChanged.connect(self.slot_game_changed)

        game_layout = QGridLayout()
        game_layout.addWidget(self.game_select_label, 0, 0)
        game_layout.addWidget(self.game_select_combo, 0, 1)

        # Template box
        self.template_tree = QTreeWidget()
        self.template_tree.setHeaderLabels(["Template", "Score", "Detections", "Age"])
        self.template_tree.setRootIsDecorated(False)
        self.template_tree.header().setSectionResizeMode(QHeaderView.ResizeToContents)
        self._populate_template_tree()

        # Trigger and pattern box
        self.trigger_tree = QTreeWidget()
        self.trigger_tree.setHeaderLabels(["Trigger", "Vibe", "Duration", "Active", "TRG"])
        self.trigger_tree.setRootIsDecorated(False)
        self.trigger_tree.header().setSectionResizeMode(QHeaderView.ResizeToContents)
        self.trigger_tree.itemChanged.connect(self.slot_trigger_changed)
        self.trigger_tree.itemDoubleClicked.connect(self.slot_trigger_double_click)
        self._populate_trigger_tree()

        # Hero selection
        self.hero_select_checkbox = QCheckBox("Special Triggers for Hero:")
        self.hero_select_checkbox.setChecked(bool(self.settings.value("hero_select_enable", type=bool)))
        self.hero_select_checkbox.checkStateChanged.connect(self.update_controller)
        self.hero_select_combo = QComboBox()
        self.hero_select_combo.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.hero_select_combo.currentTextChanged.connect(self.update_controller)
        self._populate_hero_combo()

        # Teammate hero
        self.teammate_checkbox = QCheckBox("Triggers Exclusive for Teammate:")
        self.teammate_checkbox.setToolTip("Mercy:\n- Resurrect\n- Flash Heal\n- Healing Beam\n- Damage Beam\n- Assist\n"
                                          "All heroes:\n- Save")
        self.teammate_checkbox.setChecked(bool(self.settings.value("teammate_enable", type=bool)))
        self.teammate_checkbox.checkStateChanged.connect(self.update_controller)
        self.teammate_combo = QComboBox()
        self.teammate_combo.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.teammate_combo.currentTextChanged.connect(self.update_controller)
        self._populate_teammate_combo()

        # Top widgets
        hero_layout = QGridLayout()
        hero_layout.addWidget(self.hero_select_checkbox, 0, 0)
        hero_layout.addWidget(self.hero_select_combo, 0, 1)
        hero_layout.addWidget(self.teammate_checkbox, 1, 0)
        hero_layout.addWidget(self.teammate_combo, 1, 1)

        # Modifier progress bar
        self.modifier_bar = QProgressBar()
        self.modifier_bar.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.modifier_bar.setRange(0, 1000)
        vibe_intensity = QGridLayout()
        # vibe_intensity.addWidget(QLabel("Modifier:"), 0, 0)
        # vibe_intensity.addWidget(self.modifier_bar, 0, 1)  # TODO: Progress bar modifier_bar is hidden

        # Vibration progress bar
        self.vibe_intensity_bar = QProgressBar()
        self.vibe_intensity_bar.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.vibe_intensity_bar.setRange(0, 1000)
        vibe_intensity.addWidget(QLabel("Intensity:"), 1, 0)
        vibe_intensity.addWidget(self.vibe_intensity_bar, 1, 1)

        # Widget layout
        self.left_pane = QWidget()
        left_layout = QVBoxLayout(self.left_pane)
        left_layout.addLayout(game_layout)
        left_layout.addLayout(hero_layout)
        left_layout.addWidget(self.trigger_tree)
        left_layout.addLayout(vibe_intensity)
        self.right_pane = QWidget()
        right_layout = QVBoxLayout(self.right_pane)
        right_layout.addWidget(self.template_tree)
        central_widget = QSplitter(Qt.Horizontal)
        central_widget.setChildrenCollapsible(False)
        central_widget.addWidget(self.left_pane)
        central_widget.addWidget(self.right_pane)
        self.setCentralWidget(central_widget)
        self.setWindowTitle("OverStim")
        self.setWindowIcon(QIcon(os.path.join(self.path_assets, "icon.ico")))

        # TOOL BAR #####################################################################################################

        tool_bar = self.addToolBar("OverStim")
        tool_bar.setMovable(False)

        self.action_start = QAction("Start")
        self.action_start.triggered.connect(self.slot_control_start_button)
        tool_bar.addAction(self.action_start)

        self.action_stop = QAction("Stop")
        self.action_stop.setEnabled(False)
        self.action_stop.triggered.connect(self.slot_control_stop_button)
        tool_bar.addAction(self.action_stop)

        self.action_config = QAction("Settings")
        self.action_config.triggered.connect(self.slot_settings_dialog)
        tool_bar.addAction(self.action_config)

        self.action_about = QAction("About")
        self.action_about.triggered.connect(self.slot_about_dialog)
        tool_bar.addAction(self.action_about)

        self.action_log = QAction("Log")
        self.action_log.triggered.connect(functools.partial(os.startfile, self.path_log))
        tool_bar.addAction(self.action_log)

        self.action_reset = QAction("Reset")
        self.action_reset.triggered.connect(self.slot_reset_button)
        tool_bar.addAction(self.action_reset)

        # STATUS BAR ###################################################################################################

        self.status_program = QLabel()
        self.status_program.setToolTip("Program status")
        self.status_devices = QLabel()
        self.status_devices.setToolTip("Connected devices")
        self.status_fps = QLabel()
        self.status_fps.setToolTip("Detection frames per second")
        self.status_calculation_time = QLabel()
        self.status_calculation_time.setToolTip("Calculation time per frame")
        status_bar = self.statusBar()
        status_bar.addPermanentWidget(self.status_program, 1)
        status_bar.addPermanentWidget(self.status_devices, 1)
        status_bar.addPermanentWidget(self.status_fps, 1)
        status_bar.addPermanentWidget(self.status_calculation_time, 1)

        # INITIALIZE WORKER THREAD #####################################################################################

        self.worker = Worker()
        self.worker_thread = QThread()
        self.worker.moveToThread(self.worker_thread)
        self.worker_thread.start()
        self.worker.signal_update_check.connect(self.slot_update_check)
        self.signal_update_check.connect(self.worker.update_check)

        # UPDATE CHECK AT STARTUP ######################################################################################

        if self.config.update_check_at_startup:
            try:
                last_date_str = str(self.settings.value("update_check/last_date", defaultValue="2000-01-01", type=str))
                last_date = datetime.date.fromisoformat(last_date_str)
                today = datetime.date.today()
                if today - last_date >= datetime.timedelta(days=7):
                    self.settings.setValue("update_check/last_date", today.isoformat())
                    self.signal_update_check.emit(self.version)
            except Exception:
                logging.exception("Failed to initiate update check at startup")
                self.settings.setValue("update_check/last_date", datetime.date.today().isoformat())

        # INITIALIZE PROGRAM CONTROLLER ################################################################################

        # Controller thread to perform main program functions
        self.controller_thread: ControllerThread | None = None

        # Close the application after the controller thread is stopped
        self.request_start = False
        self.request_stop = False
        self.request_emergency = False
        self.request_timer = QTimer()
        self.request_timer.timeout.connect(self.check_request)
        self.request_timer.setInterval(500)
        self.request_timer.start(500)

        # Set up global keyboard hotkey using pynput
        self.pynput_hotkey_start: keyboard.HotKey | None = None
        self.pynput_hotkey_stop: keyboard.HotKey | None = None
        self.pynput_hotkey_emergency: keyboard.HotKey | None = None
        self.pynput_listener_start: keyboard.Listener | None = None
        self.pynput_listener_stop: keyboard.Listener | None = None
        self.pynput_listener_emergency: keyboard.Listener | None = None

        # INITIALIZE PROGRAM STATE #####################################################################################
        self.update_controller()
        self.update_controller_info()
        self.apply_settings()

    def pynput_on_activate_start(self) -> None:
        logging.info("Global keyboard shortcut activated: Start")
        self.request_start = True

    def pynput_on_activate_stop(self) -> None:
        logging.info("Global keyboard shortcut activated: Stop")
        self.request_stop = True

    def pynput_on_activate_emergency(self) -> None:
        logging.info("Global keyboard shortcut activated: Stop and Close")
        self.request_emergency = True

    def check_request(self) -> None:
        if self.request_emergency:
            self.close()
        elif self.request_stop:
            self.slot_control_stop_button()
        elif self.request_start:
            self.slot_control_start_button()
        self.request_start = False
        self.request_stop = False

    def closeEvent(self, event: QCloseEvent) -> None:
        if self.controller_thread is not None:
            self.request_emergency = True
            self.slot_control_stop_button()
            event.ignore()
            return
        self.pynput_listener_start.stop()
        self.pynput_listener_stop.stop()
        self.pynput_listener_emergency.stop()
        self.worker_thread.quit()
        self.worker_thread.wait()
        event.accept()

    def apply_settings(self) -> None:
        # Update window layout
        if self.config.show_debug_info:
            self.trigger_tree.setColumnHidden(4, False)
            self.right_pane.show()
            self.resize(780, 500)
        else:
            self.trigger_tree.setColumnHidden(4, True)
            self.right_pane.hide()
            self.resize(440, 500)
        # Register keyboard shortcuts
        if self.pynput_listener_start is not None:
            self.pynput_listener_start.stop()
            self.pynput_listener_start = None
        if self.pynput_listener_stop is not None:
            self.pynput_listener_stop.stop()
            self.pynput_listener_stop = None
        if self.pynput_listener_emergency is not None:
            self.pynput_listener_emergency.stop()
            self.pynput_listener_emergency = None
        if self.config.start_keyboard_shortcut:
            try:
                keys = keyboard.HotKey.parse(self.config.start_keyboard_shortcut)
            except ValueError:
                logging.error(f'Invalid start keyboard shortcut: {self.config.start_keyboard_shortcut}')
            else:
                self.pynput_hotkey_start = keyboard.HotKey(
                    keys=keys,
                    on_activate=self.pynput_on_activate_start)
                self.pynput_listener_start = keyboard.Listener(
                    on_press=lambda k: self.pynput_hotkey_start.press(
                        self.pynput_listener_start.canonical(k)),
                    on_release=lambda k: self.pynput_hotkey_start.release(
                        self.pynput_listener_start.canonical(k)))
                self.pynput_listener_start.start()
        if self.config.stop_keyboard_shortcut:
            try:
                keys = keyboard.HotKey.parse(self.config.stop_keyboard_shortcut)
            except ValueError:
                logging.error(f'Invalid stop keyboard shortcut: {self.config.stop_keyboard_shortcut}')
            else:
                self.pynput_hotkey_stop = keyboard.HotKey(
                    keys=keys,
                    on_activate=self.pynput_on_activate_stop)
                self.pynput_listener_stop = keyboard.Listener(
                    on_press=lambda k: self.pynput_hotkey_stop.press(
                        self.pynput_listener_stop.canonical(k)),
                    on_release=lambda k: self.pynput_hotkey_stop.release(
                        self.pynput_listener_stop.canonical(k)))
                self.pynput_listener_stop.start()
        if self.config.emergency_keyboard_shortcut:
            try:
                keys = keyboard.HotKey.parse(self.config.emergency_keyboard_shortcut)
            except ValueError:
                logging.error(f'Invalid emergency keyboard shortcut: {self.config.emergency_keyboard_shortcut}')
            else:
                self.pynput_hotkey_emergency = keyboard.HotKey(
                    keys=keys,
                    on_activate=self.pynput_on_activate_emergency)
                self.pynput_listener_emergency = keyboard.Listener(
                    on_press=lambda k: self.pynput_hotkey_emergency.press(
                        self.pynput_listener_emergency.canonical(k)),
                    on_release=lambda k: self.pynput_hotkey_emergency.release(
                        self.pynput_listener_emergency.canonical(k)))
                self.pynput_listener_emergency.start()

    def get_settings_response(self, hero: str, trigger: Trigger) -> Response:
        key = f"{hero}/{trigger.setting}/response"
        response = trigger.default_response
        try:
            value = str(self.settings.value(key, type=str))
            if value:
                response = Response.from_str(value, trigger.default_response)
        except Exception as e:
            logging.error("Failed to load setting; using default.", exc_info=e)
        return response

    def get_settings_config(self) -> Config:
        default_config = Config()
        new_values = {}
        for name, default_value in default_config._asdict().items():
            key = f"config/{name}"
            value = self.settings.value(key, default_value, type=type(default_value))
            if name in CONFIG_LISTS_OF_INT:
                # noinspection PyTypeChecker
                value = [int(num) for num in value]
            new_values[name] = value
        return Config(**new_values)

    def set_settings_response(self, hero: str, trigger: Trigger, response: Response) -> None:
        key = f"{hero}/{trigger.setting}/response"
        # TODO: Save each parameter as its own setting
        value = str(response)
        self.settings.setValue(key, value)

    def set_settings_config(self, config: Config) -> None:
        for name, value in config._asdict().items():
            key = f"config/{name}"
            self.settings.setValue(key, value)

    def _populate_template_tree(self) -> None:
        """Populate the template tree with current game templates."""
        self.template_tree.clear()
        templates = data.TEMPLATES
        for template in templates:
            item = QTreeWidgetItem([template.name])
            item.setData(0, Qt.UserRole, template)
            self.template_tree.addTopLevelItem(item)

    def _populate_trigger_tree(self) -> None:
        """Populate the trigger tree with current game triggers."""
        self.trigger_tree.clear()
        triggers = data.TRIGGERS
        for trigger in triggers:
            item = QTreeWidgetItem([trigger.name, "", "", "", ""])
            item.setData(0, Qt.UserRole, trigger)
            item.setCheckState(4, Qt.Checked if trigger.default_enabled else Qt.Unchecked)
            self.trigger_tree.addTopLevelItem(item)

    def _populate_hero_combo(self) -> None:
        """Populate the hero selection combo with current game heroes."""
        self.hero_select_combo.clear()
        heroes = data.HEROES
        triggers = data.TRIGGERS
        self.hero_select_combo.addItems(sorted(heroes[hero] for hero in
                                               {trigger.hero for trigger in triggers if trigger.hero}))
        hero_key = str(self.settings.value("hero_select", type=str))
        if hero_key in heroes:
            self.hero_select_combo.setCurrentText(heroes[hero_key])

    def _populate_teammate_combo(self) -> None:
        """Populate the teammate selection combo with current game heroes."""
        self.teammate_combo.clear()
        heroes = data.HEROES
        self.teammate_combo.addItems(sorted(heroes.values()))
        hero_key = str(self.settings.value("teammate_hero", type=str))
        if hero_key in heroes:
            self.teammate_combo.setCurrentText(heroes[hero_key])

    def slot_game_changed(self, game_name: str) -> None:
        """Handle game selection change."""
        set_current_game(game_name)
        self.settings.setValue("current_game", game_name)
        
        # Reload UI elements
        self._populate_template_tree()
        self._populate_trigger_tree()
        self._populate_hero_combo()
        self._populate_teammate_combo()
        
        # Update controller if running
        self.update_controller()

    @property
    def hero_select(self) -> str:
        heroes = data.HEROES
        heroes_inv = {v: k for k, v in heroes.items()}
        if self.hero_select_checkbox.isChecked():
            return heroes_inv.get(self.hero_select_combo.currentText(), "")
        return ""

    @property
    def teammate_hero(self) -> str:
        heroes = data.HEROES
        heroes_inv = {v: k for k, v in heroes.items()}
        if self.teammate_checkbox.isChecked():
            return heroes_inv.get(self.teammate_combo.currentText(), "")
        return ""

    def slot_trigger_changed(self, item: QTreeWidgetItem, column: int) -> None:
        if column != 1:
            return
        # Save response in settings
        hero = self.hero_select
        trigger = item.data(0, Qt.UserRole)
        response = item.data(1, Qt.UserRole)
        if trigger is None or response is None:
            return
        self.set_settings_response(hero, trigger, response)
        # Save enabled in settings
        enabled = item.checkState(1) != Qt.Unchecked
        self.settings.setValue(f"{hero}/{trigger.setting}/enabled", enabled)
        # Update controller
        self.update_controller()

    def slot_trigger_double_click(self, item: QTreeWidgetItem, column: int) -> None:
        # Get initial response
        hero = self.hero_select
        trigger = item.data(0, Qt.UserRole)
        response = item.data(1, Qt.UserRole)
        if trigger is None or response is None:
            return
        # Open response edit dialog
        dialog = ResponseDialog(self, hero, trigger, response)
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
        # Ignore start button when already started
        if self.controller_thread is not None:
            return
        # Create the controller thread
        try:
            self.controller_thread = ControllerThread(self.config, self.path_assets)
        except Exception as e:
            self.slot_crash_dialog("Failed to start the controller thread.", e)
            return
        # Disable start button after a successful start
        self.action_start.setEnabled(False)
        self.action_config.setEnabled(False)
        self.action_stop.setEnabled(True)
        # Apply current user settings
        self.update_controller()
        # Start the thread
        self.controller_thread.signal_crash.connect(self.slot_crash_dialog)
        self.controller_thread.signal_update_info.connect(self.update_controller_info)
        self.controller_thread.finished.connect(self.slot_controller_finished)
        self.controller_thread.start()

    def slot_controller_finished(self) -> None:
        if self.controller_thread is None:
            return
        self.action_start.setEnabled(True)
        self.action_config.setEnabled(True)
        self.action_stop.setEnabled(False)
        self.controller_thread.quit()
        self.controller_thread.wait()
        self.controller_thread = None
        self.update_controller_info()

    def slot_control_stop_button(self) -> None:
        if self.controller_thread is None:
            return
        self.action_stop.setEnabled(False)
        self.controller_thread.stop()

    def update_controller(self) -> None:
        # Guard against early calls during initialization
        if not hasattr(self, 'teammate_checkbox') or not hasattr(self, 'controller_thread'):
            return
        
        # Remember current choice
        hero_select_enable = self.hero_select_checkbox.isChecked()
        self.settings.setValue("hero_select_enable", hero_select_enable)
        heroes = data.HEROES
        heroes_inv = {v: k for k, v in heroes.items()}
        hero_select = heroes_inv.get(self.hero_select_combo.currentText(), "")
        self.settings.setValue("hero_select", hero_select)
        teammate_enable = self.teammate_checkbox.isChecked()
        self.settings.setValue("teammate_enable", teammate_enable)
        teammate_hero = heroes_inv.get(self.teammate_combo.currentText(), "")
        self.settings.setValue("teammate_hero", teammate_hero)
        # Enable or disable menus
        self.hero_select_combo.setEnabled(hero_select_enable)
        self.teammate_combo.setEnabled(teammate_enable)
        # Set combined hero values
        hero_select = self.hero_select
        teammate_hero = self.teammate_hero
        # Load triggers and get responses
        responses: list[tuple[Trigger, Response]] = []
        self.trigger_tree.blockSignals(True)
        self.trigger_tree.clear()
        triggers_hero_dict = data.TRIGGERS_HERO_DICT
        for trigger in triggers_hero_dict[hero_select]:
            response = self.get_settings_response(hero_select, trigger)
            enabled = bool(self.settings.value(f"{hero_select}/{trigger.setting}/enabled",
                                               defaultValue=trigger.default_enabled, type=bool))
            if enabled:
                responses.append((trigger, response))
            item = QTreeWidgetItem([trigger.name])
            item.setData(0, Qt.UserRole, trigger)
            item.setData(1, Qt.UserRole, response)
            item.setCheckState(1, Qt.Checked if enabled else Qt.Unchecked)
            self.trigger_tree.addTopLevelItem(item)
        self.trigger_tree.blockSignals(False)
        # Update trigger tree
        self.update_trigger_table()
        # Update controller
        if self.controller_thread is not None:
            self.controller_thread.controller.update_user_settings(
                hero_auto_detect=False,
                hero=hero_select,
                responses=responses,
                teammate_hero=teammate_hero)

    def update_controller_info(self, controller_info: ControllerInfo | None = None) -> None:
        # Get status texts
        if controller_info is not None:
            program_status = "Started"
            self.current_hero = controller_info.current_hero
        else:
            controller_info = ControllerInfo()
            program_status = "Not started"
            self.current_hero = ""
        # Update status bar
        self.modifier_bar.setValue(round(controller_info.modifier * 1000))
        self.vibe_intensity_bar.setValue(round(controller_info.vibe_intensity * 1000))
        self.status_program.setText(program_status)
        self.status_devices.setText(f"{controller_info.devices_connected:d} Devices")
        self.status_fps.setText(f"{controller_info.fps:d} FPS")
        self.status_calculation_time.setText(f"{controller_info.calculation_time * 1000:.0f} ms")
        # Update trigger tree
        for index in range(self.trigger_tree.topLevelItemCount()):
            item = self.trigger_tree.topLevelItem(index)
            trigger = item.data(0, Qt.UserRole)
            trigger_info = controller_info.trigger_infos.get(trigger.name, TriggerInfo())
            # Active intensities
            if trigger_info.intensities:
                item.setForeground(0, self.color_highlight)
                item.setForeground(3, self.color_highlight)
                if -1.0 in trigger_info.intensities:
                    intensities_str = "Silence"
                elif len(trigger_info.intensities) == 1:
                    intensities_str = f"{sum(trigger_info.intensities) * 100:+.0f}%"
                else:
                    intensities_str = (f"{sum(trigger_info.intensities) * 100:+.0f}% "
                                       f"({len(trigger_info.intensities)}x)")
            else:
                item.setForeground(0, self.color_default)
                item.setForeground(3, self.color_default)
                intensities_str = ""
            item.setText(3, intensities_str)
            # Debug information
            if self.config.show_debug_info:
                item.setText(4, str(trigger_info.triggers))
                item.setForeground(4, self.color_highlight if trigger_info.triggers else self.color_default)
        # Update template tree
        if self.config.show_debug_info:
            for index in range(self.template_tree.topLevelItemCount()):
                item = self.template_tree.topLevelItem(index)
                template = item.data(0, Qt.UserRole)
                try:
                    template_info = controller_info.template_infos[template.name]
                except KeyError:
                    item.setText(1, "")
                    item.setText(2, "")
                    item.setText(3, "")
                else:
                    item.setText(1, f"{template_info.score * 100:.1f}")
                    item.setForeground(1, self.color_highlight if template_info.detections else self.color_default)
                    item.setText(2, str(template_info.detections))
                    item.setForeground(2, self.color_highlight if template_info.detections else self.color_default)
                    item.setText(3, f"{template_info.age_secs:.1f} secs")
                    item.setForeground(3, self.color_highlight if template_info.age_secs else self.color_default)

    def update_trigger_table(self) -> None:
        self.trigger_tree.blockSignals(True)
        for index in range(self.trigger_tree.topLevelItemCount()):
            item = self.trigger_tree.topLevelItem(index)
            if item is None:
                continue
            trigger: Trigger = item.data(0, Qt.UserRole)
            response: Response = item.data(1, Qt.UserRole)
            item.setText(1, response.vibe_str)
            item.setText(2, "" if trigger.conditional else response.duration_str)
        self.trigger_tree.blockSignals(False)

    def slot_about_dialog(self) -> None:
        about_dialog = AboutDialog(self, self.version, self.path_assets)
        about_dialog.exec()

    def slot_settings_dialog(self) -> None:
        # Open the settings dialog
        dialog = ConfigDialog(self, self.config)
        # Save updated settings
        if dialog.exec() == QDialog.Accepted:
            try:
                self.config = dialog.get_config()
            except Exception as e:
                self.slot_crash_dialog("Invalid input.", e)
            else:
                self.set_settings_config(self.config)
        # Apply updated settings to main window
        self.apply_settings()

    def slot_reset_button(self) -> None:
        message_box = QMessageBox(self)
        message_box.setIcon(QMessageBox.Warning)
        message_box.setWindowTitle("Reset")
        message_box.setText("Are you sure you want to reset everything?\n"
                            "If you press Yes, you have to restart OverStim.\n\n"
                            "Alternatively, you can reset the settings or specific triggers individually.")
        message_box.setStandardButtons(QMessageBox.Yes | QMessageBox.Cancel)
        message_box.setDefaultButton(QMessageBox.Cancel)
        result = message_box.exec()
        if result == QMessageBox.Yes:
            logging.info("Deleting all settings ...")
            self.settings.clear()
            self.close()

    def slot_crash_dialog(self, message: str, exception: BaseException) -> None:
        logging.error(message, exc_info=exception)
        message_box = QMessageBox(self)
        message_box.setIcon(QMessageBox.Critical)
        message_box.setWindowTitle(type(exception).__name__)
        message_box.setText(f"{message}\n\n{exception}")
        message_box.exec()

    def slot_update_check(self, remote_version: str) -> None:
        message_box = QMessageBox(self)
        message_box.setIcon(QMessageBox.Information)
        message_box.setWindowTitle("Update Check")
        message_box.setText(f"""
            <p>There is a new version of OverStim available:<br>
            Your version: {self.version}<br>
            Available version: {remote_version}</p>
            <p>Release notes and download:<br>
            <a href="{UPDATE_CHECK_DOWNLOAD_URL}">{UPDATE_CHECK_DOWNLOAD_URL}</a></p>
            """)
        message_box.setTextFormat(Qt.RichText)
        message_box.exec()


class ControllerThread(QThread):
    signal_crash = Signal(str, BaseException)
    signal_update_info = Signal(ControllerInfo)

    def __init__(self, config: Config, path_assets: str) -> None:
        super().__init__()
        self.controller = Controller(config, path_assets, self.signal_update_info.emit)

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
            self.signal_crash.emit("OverStim stopped with an error.", e)
        finally:
            loop.close()
        logging.info("OverStim is stopped.")


class Worker(QObject):
    signal_update_check = Signal(str)

    def update_check(self, current_version: str) -> None:
        logging.info(f"Update check: {UPDATE_CHECK_VERSION_URL}")
        try:
            with urllib.request.urlopen(UPDATE_CHECK_VERSION_URL) as resp:
                text = resp.read().decode("utf-8").strip()
            current_version_tuple = self._parse_version(current_version)
            remote_version = self._parse_version(text)
            remote_version_str = ".".join(str(v) for v in remote_version)
            is_newer = remote_version > current_version_tuple
        except Exception:
            logging.exception("Update check failed")
            return
        logging.info(f'Update check: {current_version=}, {remote_version_str=}, {is_newer=}')
        if is_newer:
            self.signal_update_check.emit(remote_version_str)

    @staticmethod
    def _parse_version(version: str) -> tuple[int, int, int]:
        """
        Convert a string like "1.2.3" into a comparable (major, minor, patch) tuple.
        Any surrounding whitespace is ignored; extra components are dropped.
        """
        # Strip whitespace then split off any "-suffix"
        core = version.strip().split("-", 1)[0]
        #  Split numbers
        parts = core.split(".")
        # Pad missing parts with zeros so "1.2" becomes (1, 2, 0)
        while len(parts) < 3:
            parts.append("0")
        # Keep only the first three numeric components
        major, minor, patch = (int(p) for p in parts[:3])
        return major, minor, patch


class ResponseDialog(QDialog):
    def __init__(self, parent: QWidget, hero: str, trigger: Trigger, response: Response) -> None:
        super().__init__(parent)
        self.trigger = trigger
        self.setWindowTitle(f"{HEROES.get(hero, "Other")} / {trigger.name}")

        # Create widgets
        self.type_combo = QComboBox()
        self.type_combo.addItems([format_enum(response_type) for response_type in ResponseType])
        self.type_combo.currentIndexChanged.connect(self.hide_ui)
        self.intensity_spin = QSpinBox()
        self.intensity_spin.setRange(0, 100)
        self.intensity_spin.setSingleStep(5)
        self.intensity_spin.setSuffix("%")
        self.duration_spin = QDoubleSpinBox()
        self.duration_spin.setRange(0.0, 60.0)
        self.duration_spin.setDecimals(1)
        self.duration_spin.setSingleStep(1.0)
        self.duration_spin.setSuffix("s")
        self.pattern_edit = QLineEdit()
        self.pattern_loop_spin = QSpinBox()
        self.pattern_loop_spin.setRange(1, 1000)
        self.disconnect_buffer_spin = QDoubleSpinBox()
        self.disconnect_buffer_spin.setRange(0.0, 5.0)
        self.disconnect_buffer_spin.setDecimals(2)
        self.disconnect_buffer_spin.setSingleStep(0.1)
        self.disconnect_buffer_spin.setSuffix("s")

        # Form layout
        self.form_layout = DescriptionFormLayout()
        self.form_layout.add_description_row(
            "Type:",
            "Select how this trigger controls vibration.",
            self.type_combo)
        self.form_layout.add_description_row(
            "Intensity:",
            "The intensity of the vibration.",
            self.intensity_spin)
        self.form_layout.add_description_row(
            "Duration:",
            "How long the vibration stays active.",
            self.duration_spin)
        self.form_layout.add_description_row(
            "Pattern:",
            "List of intensity and duration pairs.\n"
            "Example: 20% 2.5s, 65% 1s, 5% 4s\n"
            "Equivalent: 20 2.5, 65 1, 5 4",
            self.pattern_edit)
        self.form_layout.add_description_row(
            "Loop count:",
            "How often the pattern is repeated.",
            self.pattern_loop_spin)
        self.form_layout.add_description_row(
            "Disconnect buffer:",
            "How long the vibration continues after the trigger is no longer detected.",
            self.disconnect_buffer_spin)

        # Set current response
        self.set_response(response)

        # Buttons
        button_box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel | QDialogButtonBox.Reset)
        button_box.accepted.connect(self.accept)
        button_box.rejected.connect(self.reject)
        button_box.button(QDialogButtonBox.Reset).clicked.connect(
            functools.partial(self.set_response, trigger.default_response))

        # Set the main layout
        layout = QVBoxLayout()
        layout.addLayout(self.form_layout)
        layout.addWidget(button_box)
        self.setLayout(layout)

        # Initiate UI hiding state
        self.hide_ui(self.type_combo.currentIndex())

    def hide_ui(self, type_index: int) -> None:
        response_type = ResponseType(type_index + 1)
        self.form_layout.setRowVisible(
            self.intensity_spin,
            response_type is ResponseType.CONSTANT)
        self.form_layout.setRowVisible(
            self.duration_spin,
            response_type in [ResponseType.CONSTANT, ResponseType.SILENCE] and not self.trigger.conditional)
        self.form_layout.setRowVisible(
            self.pattern_edit,
            response_type is ResponseType.PATTERN)
        self.form_layout.setRowVisible(
            self.pattern_loop_spin,
            response_type is ResponseType.PATTERN and not self.trigger.conditional)
        self.form_layout.setRowVisible(
            self.disconnect_buffer_spin,
            self.trigger.conditional)
        self.adjustSize()
        parent_widget = self.parentWidget()
        if parent_widget is not None:
            self.adjustPosition(parent_widget)

    def get_response(self) -> Response:
        response = Response(
            type=ResponseType(self.type_combo.currentIndex() + 1),
            intensity=float(self.intensity_spin.value()) / 100.0,
            duration=self.duration_spin.value(),
            pattern=Pattern.from_str(self.pattern_edit.text()),
            pattern_loop=self.pattern_loop_spin.value(),
            disconnect_buffer_secs=self.disconnect_buffer_spin.value())
        response.validate()
        return response

    def set_response(self, response: Response) -> None:
        self.type_combo.setCurrentIndex(response.type.value - 1)
        self.intensity_spin.setValue(int(response.intensity * 100))
        self.duration_spin.setValue(response.duration)
        self.pattern_edit.setText(str(response.pattern))
        self.pattern_loop_spin.setValue(response.pattern_loop)
        self.disconnect_buffer_spin.setValue(response.disconnect_buffer_secs)


class ConfigDialog(QDialog):
    def __init__(self, parent: QWidget, config: Config) -> None:
        super().__init__(parent)
        self.setWindowTitle("Settings")

        # Create a form layout for the settings
        layout_1 = DescriptionFormLayout()
        tab_1 = QWidget()
        tab_1.setLayout(layout_1)

        # MAX_VIBE_INTENSITY
        self.max_vibe_intensity = QSpinBox()
        self.max_vibe_intensity.setRange(0, 100)
        self.max_vibe_intensity.setSingleStep(5)
        self.max_vibe_intensity.setSuffix("%")
        layout_1.add_description_row(
            "Max Vibe Intensity:",
            "Allows you to limit the maximum vibration intensity.",
            self.max_vibe_intensity)

        # Scale All Intensities
        self.scale_all_intensities = QSpinBox()
        self.scale_all_intensities.setRange(0, 1000)
        self.scale_all_intensities.setSingleStep(5)
        self.scale_all_intensities.setSuffix("%")
        layout_1.add_description_row(
            "Scale All Intensities:",
            "Multiplies all intensities by this value. For example with 0.5 all vibration triggers will be half as intense.",
            self.scale_all_intensities)

        # Stack Intensities
        self.stack_intensities = QCheckBox()
        layout_1.add_description_row(
            "Stack Intensities:",
            "This controls how intensity values from different triggers are handled. Intensity values from the same "
            "trigger are always stacked. If enabled, different triggers will be summed. If disabled, the maximum "
            "intensity out of all triggers will be used.",
            self.stack_intensities)

        # Create a form layout for the settings
        layout_2 = DescriptionFormLayout()
        tab_2 = QWidget()
        tab_2.setLayout(layout_2)

        # Start Keyboard Shortcut
        self.start_keyboard_shortcut = QLineEdit()
        layout_2.add_description_row(
            "Start Keyboard Shortcut:",
            "Global keyboard shortcut to start OverStim, even if the window is in the background. "
            "The default is \"<ctrl>+<shift>+a\". Leave empty to disable. Must not contain spaces. "
            "Key names: https://pynput.readthedocs.io/en/latest/keyboard.html#pynput.keyboard.Key",
            self.start_keyboard_shortcut)

        # Stop Keyboard Shortcut
        self.stop_keyboard_shortcut = QLineEdit()
        layout_2.add_description_row(
            "Stop Keyboard Shortcut:",
            "Global keyboard shortcut to stop OverStim, even if the window is in the background. "
            "The default is \"<ctrl>+<shift>+s\". Leave empty to disable. Must not contain spaces. "
            "Key names: https://pynput.readthedocs.io/en/latest/keyboard.html#pynput.keyboard.Key",
            self.stop_keyboard_shortcut)

        # EMERGENCY_STOP_KEY_COMBO
        self.emergency_keyboard_shortcut = QLineEdit()
        layout_2.add_description_row(
            "Stop And Close Keyboard Shortcut:",
            "Global keyboard shortcut to stop and close OverStim, even if the window is in the background. "
            "The default is \"<ctrl>+<shift>+<cmd>\". Leave empty to disable. Must not contain spaces. "
            "Key names: https://pynput.readthedocs.io/en/latest/keyboard.html#pynput.keyboard.Key",
            self.emergency_keyboard_shortcut)

        # Using controller
        self.using_controller = QCheckBox()
        layout_2.add_description_row(
            "Using Controller:",
            "Enable this if you're using a controller instead of mouse and keyboard. This makes sure Mercy's ability "
            "buttons in the bottom right corner of the interface get detected correctly.",
            self.using_controller)

        # Update Check At Startup
        self.update_check_at_startup = QCheckBox()
        layout_2.add_description_row(
            "Update Check At Startup:",
            f"OverStim will check for an update once a week by connecting to {UPDATE_CHECK_VERSION_URL}",
            self.update_check_at_startup)

        # Create a form layout for the settings
        layout_3 = DescriptionFormLayout()
        tab_3 = QWidget()
        tab_3.setLayout(layout_3)

        # GPU_ID
        gpu_list = get_gpu_list()
        self.gpu_id = QComboBox()
        self.gpu_id.addItems(gpu_list)
        self.gpu_id.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        self.gpu_id.setMinimumContentsLength(20)
        layout_3.add_description_row(
            "GPU ID:",
            "Select the graphics card that Overwatch is running on.",
            self.gpu_id)

        # MONITOR_ID
        monitor_list = get_monitor_list()
        self.monitor_id = QComboBox()
        self.monitor_id.addItems(monitor_list)
        self.monitor_id.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        self.monitor_id.setMinimumContentsLength(20)
        layout_3.add_description_row(
            "Monitor ID:",
            "Select the monitor that Overwatch is running on.",
            self.monitor_id)

        # MAX_REFRESH_RATE
        self.max_refresh_rate = QSpinBox()
        self.max_refresh_rate.setRange(1, 160)
        layout_3.add_description_row(
            "Max Refresh Rate:",
            "How many times per second OverStim should check the screen.",
            self.max_refresh_rate)

        # Low priority refresh rate
        self.low_priority_refresh_rate = QSpinBox()
        self.low_priority_refresh_rate.setRange(1, 160)
        layout_3.add_description_row(
            "Low Priority Refresh Rate:",
            "How many times per second OverStim should check the screen for some low priority triggers, like Kill Cam "
            "or Overtime.",
            self.low_priority_refresh_rate)

        # Screen region
        self.screen_region = QLineEdit()
        layout_3.add_description_row(
            "Screen Region:",
            "Run OverStim only on the selected screen region to detect the game in a window. "
            "Enter the coordinates left, top, right, bottom (comma separated, y-axis from top to bottom). "
            "Alternatively enter two coordinates for horizontal and vertical black bar widths. "
            "Leave empty to use the full screen.",
            self.screen_region)

        # Show detection scores
        self.show_debug_info = QCheckBox()
        layout_3.add_description_row(
            "Show Debug Information:",
            "This shows some debug information about triggers and templates.",
            self.show_debug_info)

        # Preview window
        self.preview_window = QCheckBox()
        layout_3.add_description_row(
            "Preview Window:",
            "Show a preview window of the screen visible to OverStim at 1/4 of the size. This is only for testing "
            "purposes and might increase the CPU load a little.",
            self.preview_window)

        # Create a form layout for the settings
        layout_4 = DescriptionFormLayout()
        tab_4 = QWidget()
        tab_4.setLayout(layout_4)

        # WEBSOCKET_ADDRESS
        self.websocket_address = QLineEdit()
        layout_4.add_description_row(
            "Server Address:",
            "Enter the Server Address of Intiface Central.",
            self.websocket_address)

        # EXCLUDED_DEVICE_NAMES
        self.excluded_device_names = QLineEdit()
        layout_4.add_description_row(
            "Excluded Device Names:",
            "Exclude devices from having their vibration controlled. Separate entries with a semicolon (;).",
            self.excluded_device_names)

        # Actuator Index Filter
        self.actuator_index_filter = QLineEdit()
        layout_4.add_description_row(
            "Actuator Index Filter:",
            "Include actuator indices in the vibration control. Separate entries with a semicolon (;). Leave empty to "
            "disable the filter.",
            self.actuator_index_filter)

        # CONTINUOUS_SCANNING
        self.continuous_scanning = QCheckBox()
        layout_4.add_description_row(
            "Continuous Scanning:",
            "Keep scanning for new devices while OverStim is running.",
            self.continuous_scanning)

        # USING_INTIFACE
        self.using_intiface = QCheckBox()
        layout_4.add_description_row(
            "Using Intiface:",
            "Disable this if you want to test the detection without connecting to Intiface Central.",
            self.using_intiface)

        # Set current config
        self.set_config(config)

        # Add OK and Cancel buttons
        button_box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel | QDialogButtonBox.Reset)
        button_box.accepted.connect(self.accept)
        button_box.rejected.connect(self.reject)
        button_box.button(QDialogButtonBox.Reset).clicked.connect(functools.partial(self.set_config, Config()))

        # Set the main layout
        tab_widget = QTabWidget()
        tab_widget.addTab(tab_1, "Vibration")
        tab_widget.addTab(tab_2, "General")
        tab_widget.addTab(tab_3, "Detection")
        tab_widget.addTab(tab_4, "Intiface")

        layout = QVBoxLayout()
        layout.addWidget(tab_widget)
        layout.addWidget(button_box)
        self.setLayout(layout)

    def get_config(self) -> Config:
        # Restore default emergency stop key combo
        start_keyboard_shortcut = self.start_keyboard_shortcut.text().strip()
        stop_keyboard_shortcut = self.stop_keyboard_shortcut.text().strip()
        emergency_keyboard_shortcut = self.emergency_keyboard_shortcut.text().strip()
        # Validate hotkey string
        all_keyboard_shortcuts = set()
        if start_keyboard_shortcut:
            keyboard.HotKey.parse(start_keyboard_shortcut)
            assert start_keyboard_shortcut not in all_keyboard_shortcuts, \
                f'Duplicate keyboard shortcut: {start_keyboard_shortcut}'
            all_keyboard_shortcuts.add(start_keyboard_shortcut)
        if stop_keyboard_shortcut:
            keyboard.HotKey.parse(stop_keyboard_shortcut)
            assert stop_keyboard_shortcut not in all_keyboard_shortcuts, \
                f'Duplicate keyboard shortcut: {stop_keyboard_shortcut}'
            all_keyboard_shortcuts.add(stop_keyboard_shortcut)
        if emergency_keyboard_shortcut:
            keyboard.HotKey.parse(emergency_keyboard_shortcut)
            assert emergency_keyboard_shortcut not in all_keyboard_shortcuts, \
                f'Duplicate keyboard shortcut: {emergency_keyboard_shortcut}'
            all_keyboard_shortcuts.add(emergency_keyboard_shortcut)
        # Parse screen region
        screen_region_text = self.screen_region.text().strip()
        if screen_region_text:
            screen_region = [
                int(coordinate) for coordinate in
                screen_region_text.split(", ")]
            assert all(coordinate >= 0 for coordinate in screen_region), "Screen region: Coordinates must be positive"
            if len(screen_region) == 4:
                assert screen_region[2] > screen_region[0], "Screen region: Coordinate right must be greater than left"
                assert screen_region[3] > screen_region[1], "Screen region: Coordinate bottom must be greater than top"
            elif len(screen_region) == 2:
                pass
            else:
                raise ValueError("Screen region: Enter four, two, or no coordinates")
        else:
            screen_region = []
        # Create config object
        return Config(
            max_vibe_intensity=self.max_vibe_intensity.value() / 100.0,
            scale_all_intensities=self.scale_all_intensities.value() / 100.0,
            stack_intensities=self.stack_intensities.isChecked(),
            start_keyboard_shortcut=start_keyboard_shortcut,
            stop_keyboard_shortcut=stop_keyboard_shortcut,
            emergency_keyboard_shortcut=emergency_keyboard_shortcut,
            using_controller=self.using_controller.isChecked(),
            update_check_at_startup=self.update_check_at_startup.isChecked(),
            gpu_id=self.gpu_id.currentIndex(),
            monitor_id=self.monitor_id.currentIndex(),
            max_refresh_rate=self.max_refresh_rate.value(),
            low_priority_refresh_rate=self.low_priority_refresh_rate.value(),
            screen_region=screen_region,
            show_debug_info=self.show_debug_info.isChecked(),
            preview_window=self.preview_window.isChecked(),
            websocket_address=self.websocket_address.text(),
            excluded_device_names=([name.strip() for name in self.excluded_device_names.text().split(';')]
                                   if self.excluded_device_names.text().strip() else []),
            actuator_index_filter=([int(index.strip()) for index in self.actuator_index_filter.text().split(';')]
                                   if self.actuator_index_filter.text().strip() else []),
            continuous_scanning=self.continuous_scanning.isChecked(),
            using_intiface=self.using_intiface.isChecked())

    def set_config(self, config: Config) -> None:
        self.max_vibe_intensity.setValue(int(config.max_vibe_intensity * 100))
        self.scale_all_intensities.setValue(int(config.scale_all_intensities * 100))
        self.stack_intensities.setChecked(config.stack_intensities)
        self.start_keyboard_shortcut.setText(config.start_keyboard_shortcut)
        self.stop_keyboard_shortcut.setText(config.stop_keyboard_shortcut)
        self.emergency_keyboard_shortcut.setText(config.emergency_keyboard_shortcut)
        self.using_controller.setChecked(config.using_controller)
        self.update_check_at_startup.setChecked(config.update_check_at_startup)
        self.gpu_id.setCurrentIndex(config.gpu_id)
        self.monitor_id.setCurrentIndex(config.monitor_id)
        self.max_refresh_rate.setValue(config.max_refresh_rate)
        self.low_priority_refresh_rate.setValue(config.low_priority_refresh_rate)
        self.screen_region.setText(", ".join(str(coordinate) for coordinate in config.screen_region))
        self.show_debug_info.setChecked(config.show_debug_info)
        self.preview_window.setChecked(config.preview_window)
        self.websocket_address.setText(config.websocket_address)
        self.excluded_device_names.setText("; ".join(config.excluded_device_names))
        self.actuator_index_filter.setText("; ".join(str(index) for index in config.actuator_index_filter))
        self.continuous_scanning.setChecked(config.continuous_scanning)
        self.using_intiface.setChecked(config.using_intiface)


class AboutDialog(QDialog):
    PROGRAM_TEXT = """
        <p><b>OverStim {}</b><br>
        Controls sex toys based on the game Overwatch</p>

        <p>Copyright © 2023-2025 <a href="https://github.com/cryo-es/OverStim">cryo-es</a><br>
        Copyright © 2024-2026 <a href="mailto:pharmercy69@protonmail.ch">Pharmercy69</a></p>

        <p>Homepage: <a href="https://overstim.pharmercy.de/">https://overstim.pharmercy.de/</a><br>
        Repository: <a href="https://codeberg.org/pharmercy/OverStim">https://codeberg.org/pharmercy/OverStim</a></p>

        <p>The OverStim software and website are not affiliated with, endorsed by, or in any way officially connected with Blizzard
or Overwatch. Intiface is a registered trademark of Nonpolynomial Labs, LLC.</p>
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


class DescriptionFormLayout(QFormLayout):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._description_rows: dict[QWidget, tuple[QWidget, ...]] = {}

    def add_description_row(
            self,
            text: str,
            description: str,
            field: QWidget,
    ) -> None:
        # Main label and widget
        text_label = QLabel(text)
        self.addRow(text_label, field)
        # Detailed description
        description_label = QLabel(description)
        description_label.setWordWrap(True)
        description_label.setForegroundRole(QPalette.PlaceholderText)
        self.addRow(description_label)
        # Additional space for improved layout
        spacer_widget = QWidget()
        spacer_widget.setFixedHeight(10)
        self.addRow(spacer_widget)
        # Save description rows for visibility control
        self._description_rows[field] = (description_label, spacer_widget)

    def setRowVisible(self, field: QWidget, visible: bool) -> None:
        super().setRowVisible(field, visible)
        if field in self._description_rows:
            for widget in self._description_rows[field]:
                super().setRowVisible(widget, visible)
