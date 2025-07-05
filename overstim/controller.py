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
import logging
import os
import time
from collections import defaultdict
from collections.abc import Mapping, Callable, Sequence
from typing import NamedTuple

from buttplug import Client, WebsocketConnector, ProtocolSpec, Device

from .computer_vision import ComputerVision
from .model import Trigger, Response, Trigger2, Hero
from .utils import Config, FPSCalculator
from .vibe import VibeManager


class TriggerInfo(NamedTuple):
    score: float | None = None
    condition: bool = False
    intensities: list[float] = []


class ControllerInfo(NamedTuple):
    vibe_intensity: float = 0.0
    current_hero: Hero = Hero.OTHER
    devices_connected: int = 0
    fps: int = 0
    calculation_time: float = 0.0
    trigger_infos: dict[Trigger2, TriggerInfo] = {}


class Controller:
    def __init__(self, config: Config, asset_path: str, update_info: Callable[[ControllerInfo], None]) -> None:
        self.config = config
        self.update_info = update_info

        # Input attributes
        self.responses: Mapping[Hero, Sequence[tuple[Trigger, Response]]] = {}
        self.stop_request = False

        # Prepare resources
        self.client = Client("OverStim", ProtocolSpec.v3)
        self.vibe_manager = VibeManager(self.config)
        self.computer_vision = ComputerVision(self.config, os.path.join(asset_path, "templates"))

        # Program state
        self.fps_calculator = FPSCalculator()
        self.state_device_count = 0
        self.hero = Hero.OTHER
        self.detected_hero = Hero.OTHER
        self.detected_hero_time = 0.0
        self.last_hero_detection_attempt_time = 0.0
        self.hero_auto_detect = True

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
            await self.vibe_manager.stop_all_devices(self.get_devices())
            self.computer_vision.stop_capturing()
            if self.config.using_intiface and self.client.connected:
                if scanning:
                    await self.client.stop_scanning()
                await self.client.disconnect()
                logging.info("Disconnected.")

    async def loop(self) -> None:
        self.computer_vision.start_capturing(self.config.max_refresh_rate)

        # Initialize variables
        counter = 0
        start_time = time.time()
        previous_detections: dict[str, int] = defaultdict(int)

        # Special functions
        resurrecting_time: float | None = None

        while not self.stop_request:
            # Gives main time to respond to pings from Intiface
            await asyncio.sleep(0)

            if self.config.using_intiface:
                assert self.client.connected, "Lost connection to Intiface."

            counter += 1
            devices = self.get_devices()
            current_time = time.time()
            await self.vibe_manager.update(devices, current_time)

            self.computer_vision.wait_for_frame()
            processing_time_start = time.time()
            self.computer_vision.capture_frame()

            # Special Resurrect trigger processing
            resurrect_trigger = None
            resurrect_response = None
            resurrect_cancelled_trigger = None
            resurrect_cancelled_response = None
            for trigger, response in self.responses[self.hero]:
                if trigger.name == "Resurrect":
                    resurrect_trigger = trigger
                    resurrect_response = response
                elif trigger.name == "Resurrect Cancelled":
                    resurrect_cancelled_trigger = trigger
                    resurrect_cancelled_response = response
            resurrect_flag = resurrect_trigger is not None or resurrect_cancelled_trigger is not None
            if resurrect_flag:
                count = self.computer_vision.detect("mercy_resurrect_cd")[0]
                new_detections = count - previous_detections["mercy_resurrect_cd"]
                previous_detections["mercy_resurrect_cd"] = count
                if new_detections > 0:
                    resurrecting_time = current_time
                if resurrecting_time is not None:
                    if current_time - resurrecting_time < 0.3:
                        if self.computer_vision.detect("save")[0] > 0:
                            if resurrect_trigger is not None:
                                self.vibe_manager.add_vibe(resurrect_trigger, resurrect_response)
                            resurrecting_time = None
                    else:
                        if resurrect_cancelled_trigger is not None:
                            self.vibe_manager.add_vibe(resurrect_cancelled_trigger, resurrect_cancelled_response)
                        resurrecting_time = None

            # Standard trigger process for triggers with assigned template
            trigger_infos = {}
            for trigger, response in self.responses[self.hero]:
                if not trigger.automatic:
                    continue
                if trigger.name == "Save" and resurrect_flag:
                    continue
                count, score = self.computer_vision.detect(trigger.template)
                condition = count > 0
                new_detections = count - previous_detections[trigger.template]
                previous_detections[trigger.template] = count

                # Toggle conditional triggers
                if trigger.conditional:
                    self.vibe_manager.toggle_vibe_to_condition(trigger, response, condition)

                # Add non-conditional triggers
                else:
                    for num in range(new_detections):
                        self.vibe_manager.add_vibe(trigger, response)

            # Create trigger info
            for trigger, response in self.responses[self.hero]:
                count, score = self.computer_vision.detections.get(trigger.template, (0, None))
                condition = count > 0
                trigger_infos[trigger.enum] = TriggerInfo(
                    score=score,
                    condition=condition,
                    intensities=self.vibe_manager.all_intensities[trigger.name])

            if self.hero_auto_detect and self.detected_hero is not self.hero:
                logging.info(f"Hero switch detected: {self.detected_hero}")
                self.vibe_manager.clear_vibes()
                self.switch_hero(self.hero_auto_detect, self.detected_hero)

            processing_time_end = time.time()
            self.update_info(ControllerInfo(
                vibe_intensity=self.vibe_manager.real_intensity,
                current_hero=self.hero,
                devices_connected=len(devices),
                fps=self.fps_calculator.update(current_time),
                calculation_time=processing_time_end - processing_time_start,
                trigger_infos=trigger_infos))

        await self.vibe_manager.stop_all_devices(self.get_devices())
        logging.info("Stopped.")

        duration = time.time() - start_time
        logging.info(
            f"Loops: {counter} | "
            f"Loops per second: {round(counter / max(duration, 1.0), 2)} | "
            f"Avg. time: {round(1000 * (duration / max(counter, 1)), 2)}ms")

    def get_devices(self) -> list[Device]:
        return [device for device in self.client.devices.values()
                if device.name not in self.config.excluded_device_names]

    def update_user_settings(
            self,
            hero_auto_detect: bool,
            hero: Hero,
            responses: Mapping[Hero, Sequence[tuple[Trigger, Response]]],
    ) -> None:
        self.switch_hero(hero_auto_detect, hero)
        self.responses = responses

    def switch_hero(self, hero_auto_detect: bool, hero: Hero) -> None:
        self.hero_auto_detect = hero_auto_detect
        if not hero_auto_detect:
            self.hero = hero
