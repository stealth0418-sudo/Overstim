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
import logging
import os
import time
from collections import defaultdict
from collections.abc import Callable, Sequence

from buttplug import Client, WebsocketConnector, ProtocolSpec, Device

from .computer_vision import ComputerVision
from . import data
from .model import Trigger, Response, TriggerInfo, ControllerInfo, ResponseType
from .utils import Config, FPSCalculator
from .vibe import VibeManager


class Controller:
    def __init__(self, config: Config, asset_path: str, update_info: Callable[[ControllerInfo], None]) -> None:
        self.config = config
        self.update_info = update_info

        # Input attributes
        self.responses: Sequence[tuple[Trigger, Response]] = {}
        self.stop_request = False

        # Prepare resources
        self.client = Client("OverStim", ProtocolSpec.v3)
        self.vibe_manager = VibeManager(self.config)
        self.computer_vision = ComputerVision(self.config, os.path.join(asset_path, "templates"))

        # Program state
        self.fps_calculator = FPSCalculator()
        self.state_device_count = 0
        self.hero = ""
        self.detected_hero = ""
        self.detected_hero_time = 0.0
        self.last_hero_detection_attempt_time = 0.0
        self.hero_auto_detect = True
        self.teammate_hero = ""
        self.last_log_time = 0.0
        self.devices: list[Device] = []

    async def run(self) -> None:
        scanning = False
        try:

            # Connect to Intiface
            if self.config.using_intiface:
                connector = WebsocketConnector(self.config.websocket_address, logger=self.client.logger)
                await self.client.connect(connector)
                logging.info("Connected to Intiface")

                if self.client.connected:
                    await self.client.start_scanning()
                    scanning = True
                    if not self.config.continuous_scanning:
                        await asyncio.sleep(0.2)
                        await self.client.stop_scanning()
                        scanning = False
                    logging.info("Started scanning")

            # Run main loop
            await self.loop()

        finally:
            await self.vibe_manager.stop_all_devices(self.devices)
            self.computer_vision.stop_capturing()
            if self.config.using_intiface and self.client.connected:
                if scanning:
                    await self.client.stop_scanning()
                await self.client.disconnect()
                logging.info("Disconnected.")

    async def loop(self) -> None:
        self.computer_vision.start_capturing()

        # Add startup vibe pattern
        self._update_devices()
        current_time = time.time()
        await self.vibe_manager.update(self.devices, current_time)
        trigger_start = data.TRIGGER_START
        self.vibe_manager.add_vibe(trigger_start, trigger_start.default_response)

        # Initialize variables
        trigger_starting_times: dict[str, list[float]] = defaultdict(list)

        while not self.stop_request:
            # Gives main time to respond to pings from Intiface
            await asyncio.sleep(0)

            if self.config.using_intiface:
                assert self.client.connected, "Lost connection to Intiface."

            current_time = time.time()
            await self.vibe_manager.update(self.devices, current_time)

            self.computer_vision.wait_for_frame(current_time)
            processing_time_start = time.time()
            self.computer_vision.capture_frame()

            # Standard trigger process for triggers with assigned template
            trigger_infos = {}
            for trigger, response in self.responses:

                # Skip non-silence triggers if silenced
                if response.type is not ResponseType.SILENCE and self.vibe_manager.is_silenced():
                    detection_count = 0

                # Make a new detection
                else:
                    detection_count = 1000000
                    for template in trigger.templates:
                        if template == "saved_teammate" and not self.teammate_hero:
                            continue
                        if template == "mercy_beams_teammate" and (not self.teammate_hero or self.hero != "mercy"):
                            continue
                        template_info = self.computer_vision.detect(template, self.teammate_hero, current_time)
                        detection_count = min(detection_count, template_info.detections)
                        if detection_count <= 0:
                            break
                    if detection_count == 1000000:
                        logging.warning(f"Trigger {trigger.name} has no templates")
                        detection_count = 0

                # Toggle conditional triggers
                if trigger.conditional:
                    trigger_count = detection_count
                    condition = detection_count > 0
                    self.vibe_manager.toggle_vibe_to_condition(trigger, response, condition)

                # Handle non-conditional triggers
                else:

                    # Expire old triggers
                    while trigger_starting_times[trigger.name] and \
                            trigger_starting_times[trigger.name][0] < current_time - trigger.expiry_secs:
                        del trigger_starting_times[trigger.name][0]
                    trigger_count = len(trigger_starting_times[trigger.name])

                    # Calculate new triggers
                    new_trigger_count = max(detection_count - trigger_count, 0)

                    # Workaround to prevent Save for Resurrects
                    if trigger.name != "Save" or not trigger_starting_times["Resurrect"]:
                        # Save new trigger and add vibration
                        for _ in range(new_trigger_count):
                            trigger_starting_times[trigger.name].append(current_time)
                            self.vibe_manager.add_vibe(trigger, response)
                        trigger_count = len(trigger_starting_times[trigger.name])

                # Create trigger info
                trigger_infos[trigger.name] = TriggerInfo(
                    detections=detection_count,
                    triggers=trigger_count,
                    intensities=self.vibe_manager.all_intensities[trigger.name])

            if self.hero_auto_detect and self.detected_hero != self.hero:
                logging.info(f"Hero switch detected: {self.detected_hero}")
                self.switch_hero(self.hero_auto_detect, self.detected_hero)

            # Collect controller info
            processing_time_end = time.time()
            controller_info = ControllerInfo(
                modifier=0.0,
                vibe_intensity=self.vibe_manager.real_intensity,
                current_hero=self.hero,
                devices_connected=len(self.devices),
                fps=self.fps_calculator.update(current_time),
                calculation_time=processing_time_end - processing_time_start,
                trigger_infos=trigger_infos,
                template_infos=self.computer_vision.detections_frame)

            # Log controller info every 10 seconds
            if self.last_log_time + 10.0 < current_time:
                self._update_devices()
                self.last_log_time = current_time
                logging.debug(str(controller_info))

            # Send controller info to the user interface
            self.update_info(controller_info)

        await self.vibe_manager.stop_all_devices(self.devices)
        logging.info("Stopped.")

    def _update_devices(self) -> None:
        self.devices = [
            device for device in self.client.devices.values()
            if device.name not in self.config.excluded_device_names]

    def update_user_settings(
            self,
            hero_auto_detect: bool,
            hero: str,
            responses: Sequence[tuple[Trigger, Response]],
            teammate_hero: str,
    ) -> None:
        logging.info(f"Updating controller settings: {hero_auto_detect=}, {hero=}, {responses=}, {teammate_hero=}")

        # Also clears vibes for no longer included responses
        self.switch_hero(hero_auto_detect, hero)

        # Put silence responses first, so other triggers can be skipped
        self.responses = sorted(responses, key=lambda x: x[1].type is not ResponseType.SILENCE)

        self.teammate_hero = teammate_hero

    def switch_hero(self, hero_auto_detect: bool, hero: str) -> None:
        self.hero_auto_detect = hero_auto_detect
        if not hero_auto_detect:
            self.hero = hero
        self.vibe_manager.clear_vibes()
