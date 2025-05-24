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

import logging
from collections import defaultdict
from collections.abc import Iterable, Sequence
from typing import NamedTuple

import buttplug

from .triggers import Response, Trigger
from .utils import clamp_value, round_value_to_nearest_step, ConfigReader, Pattern


class BuiltVibration(NamedTuple):
    intensity: float
    expiry: float


class Vibe:
    def __init__(self, response: Response, trigger: Trigger, current_time: float) -> None:
        self.pattern = response.pattern
        self.built_pattern = self._build_pattern(current_time)
        self.trigger = trigger
        self.current_index = 0
        self.creation_time = current_time

        if response.total_duration is not None:
            self.expiry = current_time + response.total_duration
        elif response.loop_count:
            self.expiry = current_time + ((self.built_pattern[-1].expiry - current_time) * response.loop_count)
        else:
            self.expiry = None

    def _build_pattern(self, current_time: float) -> list[BuiltVibration]:
        built_pattern = []
        expiry = current_time
        for vibration in self.pattern:
            expiry += vibration.duration
            built_pattern.append(BuiltVibration(intensity=vibration.intensity, expiry=expiry))
        return built_pattern

    def get_intensity(self, current_time: float) -> float | None:
        if self.expiry is not None and current_time >= self.expiry:
            return None
        while current_time >= self.built_pattern[self.current_index].expiry:
            self.current_index += 1
            if self.current_index > len(self.built_pattern) - 1:
                self.current_index = 0
                # TODO: avoid rebuilding the pattern so often, it's inefficient
                self.built_pattern = self._build_pattern(current_time)
        return self.built_pattern[self.current_index].intensity


class PermanentVibe(Vibe):
    def __init__(self, pattern: Pattern, trigger: Trigger, current_time: float) -> None:
        response = Response(pattern=pattern)
        super().__init__(response=response, trigger=trigger, current_time=current_time)


class VibeManager:
    def __init__(self, config: ConfigReader) -> None:
        self.config = config
        self.current_time = 0.0
        self.vibes: dict[Trigger, list[Vibe]] = defaultdict(list)
        self.current_intensity = 0.0
        self.real_intensity = 0.0

    def _add_vibe(self, vibe: Vibe) -> None:
        self.vibes[vibe.trigger].append(vibe)

    def add_vibe(self, trigger: Trigger, response: Response) -> None:
        self._add_vibe(Vibe(response, trigger, self.current_time))

    def _remove_vibe(self, vibe: Vibe) -> None:
        self.vibes[vibe.trigger].remove(vibe)
        if not self.vibes[vibe.trigger]:
            del self.vibes[vibe.trigger]

    def remove_vibe_by_trigger(self, trigger: Trigger) -> None:
        try:
            del self.vibes[trigger][0]
        except IndexError:
            pass

    def toggle_vibe_to_condition(self, trigger: Trigger, response: Response, condition: bool) -> None:
        vibe_exists_for_trigger = self.vibe_exists_for_trigger(trigger)
        if condition and not vibe_exists_for_trigger:
            self.add_vibe(trigger, response)
        elif not condition and vibe_exists_for_trigger:
            self.remove_vibe_by_trigger(trigger)

    def clear_vibes(self, triggers: Iterable[Trigger] | None = None) -> None:
        if triggers is None:
            self.vibes.clear()
        else:
            for trigger in triggers:
                del self.vibes[trigger]

    async def stop_all_devices(self, devices: Sequence[buttplug.Device]) -> None:
        self.clear_vibes()
        for device in devices:
            await device.stop()
        self.current_intensity = 0
        self.real_intensity = 0
        logging.info("Stopped all devices.")

    def vibe_exists_for_trigger(self, trigger: Trigger) -> bool:
        return bool(self.vibes[trigger])

    def vibe_for_trigger_created_within_seconds(self, trigger: Trigger, seconds: float) -> bool:
        for vibe in self.vibes[trigger]:
            if vibe.creation_time > self.current_time - seconds:
                return True
        return False

    def count_vibes_for_trigger(self, trigger: Trigger) -> int:
        return len(self.vibes[trigger])

    def _get_total_intensity(self) -> float:
        total_intensity = 0.0
        for vibes in self.vibes.values():
            for vibe in vibes:
                intensity = vibe.get_intensity(self.current_time)
                if intensity is None:
                    self._remove_vibe(vibe)
                else:
                    total_intensity += intensity
        return total_intensity

    async def _update_intensity_for_devices(self, devices: Sequence[buttplug.Device]) -> None:
        for device in devices:
            try:
                # Send new intensity to every actuator within the device
                actuator_intensities = []
                for actuator in device.actuators:

                    # Set actuator intensity to the closest step supported by that actuator, and limit it to the
                    # user-defined max intensity
                    actuator_min_intensity_step = 1 / actuator.step_count
                    actuator_max_intensity = round_value_to_nearest_step(self.config.MAX_VIBE_INTENSITY,
                                                                         actuator_min_intensity_step)
                    while actuator_max_intensity > self.config.MAX_VIBE_INTENSITY:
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

    def print_active_triggers(self) -> None:
        active_triggers = []
        for trigger, vibes in self.vibes.items():
            trigger_quantity = len(vibes)
            # Trigger quantity should never be less than 1, because any time the last vibe for a trigger is removed,
            # that trigger is also removed.
            active_triggers.append(trigger if trigger_quantity == 1 else f"{trigger} (x{trigger_quantity})")
        if active_triggers:
            logging.info(", ".join(active_triggers))

    async def update(self, devices: Sequence[buttplug.Device], current_time: float) -> None:
        self.current_time = current_time
        latest_intensity = self._get_total_intensity()
        if self.config.SCALE_ALL_INTENSITIES_BY_MAX_INTENSITY:
            latest_intensity *= self.config.MAX_VIBE_INTENSITY
        latest_intensity = abs(round(latest_intensity, 4))
        if self.current_intensity != latest_intensity:
            self.current_intensity = latest_intensity
            latest_clamped_intensity = clamp_value(self.current_intensity, self.config.MAX_VIBE_INTENSITY,
                                                   value_name="intensity")
            logging.info(f"Updated intensity: {self.current_intensity * 100:.0f}%" + (
                "" if self.current_intensity == latest_clamped_intensity else f" ({latest_clamped_intensity})"))
            if self.real_intensity != latest_clamped_intensity:
                self.real_intensity = latest_clamped_intensity
                self.print_active_triggers()
                await self._update_intensity_for_devices(devices)
