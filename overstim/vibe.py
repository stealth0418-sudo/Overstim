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

import logging
from collections import defaultdict
from collections.abc import Sequence
from typing import NamedTuple

import buttplug

from .model import Trigger, Response, ResponseType
from .utils import clamp_value, round_value_to_nearest_step, Config


class BuiltVibration(NamedTuple):
    intensity: float
    expiry: float


class Vibe:
    def __init__(self, trigger: Trigger, response: Response, creation_time: float) -> None:
        self.trigger = trigger
        self.response = response
        self.creation_time = creation_time

    def get_intensity(self, current_time: float) -> float | None:
        timestamp = current_time - self.creation_time
        unlimited = self.trigger.conditional
        return self.response.get_intensity(timestamp, unlimited)


class VibeManager:
    def __init__(self, config: Config) -> None:
        self.config = config
        self.current_time = 0.0
        self.last: dict[str, float] = defaultdict(float)
        self.vibes: dict[str, list[Vibe]] = defaultdict(list)
        self.current_intensity = 0.0
        self.real_intensity = 0.0
        self.all_intensities: dict[str, list[float]] = defaultdict(list)

    def add_vibe(self, trigger: Trigger, response: Response) -> None:
        if response.type is ResponseType.SILENCE:
            self.clear_non_silent_vibes()
        vibe = Vibe(trigger, response, self.current_time)
        self.vibes[trigger.name].append(vibe)

    def toggle_vibe_to_condition(self, trigger: Trigger, response: Response, condition: bool) -> None:
        vibe_exists_for_trigger = self.vibe_exists_for_trigger(trigger.name)
        if condition:
            if not vibe_exists_for_trigger:
                if response.type is ResponseType.SILENCE:
                    self.clear_non_silent_vibes()
                self.add_vibe(trigger, response)
            self.last[trigger.name] = self.current_time
        else:
            if vibe_exists_for_trigger and \
                    self.current_time - self.last[trigger.name] > response.disconnect_buffer_secs:
                self.clear_vibes(trigger.name)

    def clear_vibes(self, trigger_name: str | None = None) -> None:
        if trigger_name is None:
            self.vibes.clear()
        else:
            self.vibes[trigger_name].clear()

    def clear_non_silent_vibes(self) -> None:
        for trigger_name in list(self.vibes.keys()):
            try:
                vibe = self.vibes[trigger_name][0]
            except IndexError:
                continue
            if vibe.response.type is not ResponseType.SILENCE:
                del self.vibes[trigger_name]

    async def stop_all_devices(self, devices: Sequence[buttplug.Device]) -> None:
        self.clear_vibes()
        for device in devices:
            await device.stop()
        self.current_intensity = 0
        self.real_intensity = 0
        logging.info("Stopped all devices.")

    def vibe_exists_for_trigger(self, trigger_name: str) -> bool:
        return bool(self.vibes[trigger_name])

    def _get_total_intensity(self) -> float:
        total_intensity = 0.0
        response_type_silence = False
        self.all_intensities.clear()
        for trigger_name, vibes in self.vibes.items():
            total_trigger_intensity = 0.0
            for vibe in vibes:
                intensity = vibe.get_intensity(self.current_time)
                if intensity is None:
                    self.vibes[trigger_name].remove(vibe)
                    continue
                total_trigger_intensity += intensity
                self.all_intensities[trigger_name].append(intensity)
                if intensity == -1.0:
                    response_type_silence = True
            if self.config.stack_intensities:
                total_intensity += total_trigger_intensity
            else:
                total_intensity = max(total_trigger_intensity, total_intensity)
        if response_type_silence:
            return 0.0
        return total_intensity

    def is_silenced(self) -> bool:
        for vibes in self.vibes.values():
            for vibe in vibes:
                if vibe.get_intensity(self.current_time) == -1.0:
                    return True
        return False

    async def _update_intensity_for_devices(self, devices: Sequence[buttplug.Device]) -> None:
        for device in devices:
            try:
                # Send new intensity to every actuator within the device
                actuator_intensities = []
                for actuator in device.actuators:

                    if self.config.actuator_index_filter and actuator.index not in self.config.actuator_index_filter:
                        continue

                    # Set actuator intensity to the closest step supported by that actuator, and limit it to the
                    # user-defined max intensity
                    actuator_min_intensity_step = 1 / actuator.step_count
                    actuator_max_intensity = round_value_to_nearest_step(self.config.max_vibe_intensity,
                                                                         actuator_min_intensity_step)
                    while actuator_max_intensity > self.config.max_vibe_intensity:
                        actuator_max_intensity -= actuator_min_intensity_step
                    actuator_intensity = clamp_value(
                        round_value_to_nearest_step(self.real_intensity, actuator_min_intensity_step),
                        actuator_max_intensity, value_name="actuator intensity")
                    actuator_intensities.append(actuator_intensity)

                    await actuator.command(actuator_intensity)

                # Print new intensities of device actuators
                intensity_string = f"[{device.name}] Vibe 1: {actuator_intensities[0]}"
                for index in range(len(actuator_intensities) - 1):
                    intensity_string = f"{intensity_string}, Vibe {index + 2}: {actuator_intensities[index + 1]}"
                logging.info(intensity_string)

            except Exception as device_intensity_update_error:
                logging.warning(f"Stopping {device.name} due to an error while altering its vibration.")
                logging.error(device_intensity_update_error)
                await device.stop()

    async def update(self, devices: Sequence[buttplug.Device], current_time: float) -> None:
        self.current_time = current_time
        latest_intensity = self._get_total_intensity()
        latest_intensity *= self.config.scale_all_intensities
        if self.current_intensity != latest_intensity:
            self.current_intensity = latest_intensity
            latest_clamped_intensity = clamp_value(self.current_intensity, self.config.max_vibe_intensity,
                                                   value_name="intensity")
            if self.real_intensity != latest_clamped_intensity:
                self.real_intensity = latest_clamped_intensity
                await self._update_intensity_for_devices(devices)
