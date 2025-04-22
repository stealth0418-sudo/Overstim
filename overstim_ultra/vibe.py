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

import re


class Vibe:
    def __init__(self, pattern, trigger, current_time, loop_count=None, total_duration=None):
        self.pattern_template = [{"Intensity": pair[0], "Expiry": pair[1]} for pair in pattern]
        self.pattern = self._build_pattern(current_time)
        self.trigger = trigger
        self.current_index = 0
        self.creation_time = current_time

        if total_duration:
            self.expiry = current_time + total_duration
        elif loop_count:
            self.expiry = current_time + ((self.pattern[-1]["Expiry"] - current_time) * loop_count)
        else:
            # Hopefully nobody has a session this long
            self.expiry = current_time * 2

    def _build_pattern(self, current_time):
        pattern = []
        expiry = current_time
        for pair in self.pattern_template:
            expiry += pair["Expiry"]
            pattern.append({"Intensity": pair["Intensity"], "Expiry": expiry})
        return pattern

    def get_intensity(self, current_time):
        if current_time >= self.expiry:
            return -1
        while current_time >= self.pattern[self.current_index]["Expiry"]:
            self.current_index += 1
            if self.current_index > len(self.pattern) - 1:
                self.current_index = 0
                self.pattern = self._build_pattern(current_time)
        return self.pattern[self.current_index]["Intensity"]


class PermanentVibe(Vibe):
    def __init__(self, pattern, trigger, current_time):
        super().__init__(pattern=pattern, trigger=trigger, current_time=current_time)


class TimedVibe(Vibe):
    def __init__(self, pattern, trigger, total_duration, current_time):
        super().__init__(pattern=pattern, trigger=trigger, current_time=current_time, total_duration=total_duration)


class LoopedVibe(Vibe):
    def __init__(self, pattern, trigger, loop_count, current_time):
        super().__init__(pattern=pattern, trigger=trigger, current_time=current_time, loop_count=loop_count)


class VibeManager:
    def __init__(self):
        self.stopped = True
        self.current_time = 0
        self.vibes = {}
        self.current_intensity = 0
        self.real_intensity = 0

    def _add_vibe(self, vibe):
        if not self.stopped:
            self.vibes.setdefault(vibe.trigger, []).append(vibe)

    def add_permanent_vibe(self, amount, trigger):
        # The 60 here is arbitrary, as the pattern only has one intensity
        self._add_vibe(PermanentVibe([[amount, 60]], trigger, self.current_time))

    def add_timed_vibe(self, amount, trigger, duration):
        self._add_vibe(TimedVibe([[amount, duration]], trigger, duration, self.current_time))

    def add_permanent_pattern(self, pattern, trigger):
        self._add_vibe(PermanentVibe(pattern, trigger, self.current_time))

    def add_timed_pattern(self, pattern, trigger, duration):
        self._add_vibe(TimedVibe(pattern, trigger, duration, self.current_time))

    def add_looped_pattern(self, pattern, trigger, loop_count):
        self._add_vibe(LoopedVibe(pattern, trigger, loop_count, self.current_time))

    def _remove_vibe(self, vibe):
        self.vibes[vibe.trigger].remove(vibe)
        if not self.vibes[vibe.trigger]:
            del self.vibes[vibe.trigger]

    def remove_vibe_by_trigger(self, trigger, index=0):
        # Index of 0 removes the oldest vibe, index of -1 removes the newest vibe.
        if self.vibe_exists_for_trigger(trigger):
            vibe = self._get_vibes([trigger])[index]
            self._remove_vibe(vibe)

    def remove_pattern_by_trigger(self, trigger, index=0):
        self.remove_vibe_by_trigger(trigger=trigger, index=index)

    def toggle_vibe_to_condition(self, trigger, intensity, condition):
        vibe_exists_for_trigger = self.vibe_exists_for_trigger(trigger)
        if condition and not vibe_exists_for_trigger:
            self.add_permanent_vibe(intensity, trigger)
        elif not condition and vibe_exists_for_trigger:
            self.remove_vibe_by_trigger(trigger)

    def toggle_pattern_to_condition(self, trigger, pattern, condition):
        vibe_exists_for_trigger = self.vibe_exists_for_trigger(trigger)
        if condition and not vibe_exists_for_trigger:
            self.add_permanent_pattern(pattern, trigger)
        elif not condition and vibe_exists_for_trigger:
            self.remove_vibe_by_trigger(trigger)

    def clear_vibes(self, triggers=None):
        if triggers is None:
            self.vibes.clear()
        else:
            for trigger in triggers:
                del self.vibes[trigger]

    def clear_vibes_matching_regex(self, regex_pattern):
        regex = re.compile(regex_pattern)
        triggers = [trigger for trigger in self.vibes.keys() if regex.match(trigger)]
        self.clear_vibes(triggers)

    async def stop_all_devices(self):
        self.stopped = True
        self.clear_vibes()
        for device in get_devices():
            await device.stop()
        self.current_intensity = 0
        self.real_intensity = 0
        print("Stopped all devices.")
        window["-CURRENT_INTENSITY-"].update("0%")

    def _get_vibes(self, triggers=None):
        if triggers is None:
            triggers = self.vibes.keys()
        list_of_vibes = []
        for trigger in triggers:
            list_of_vibes.extend(self.vibes.get(trigger, []))
        return list_of_vibes

    def vibe_exists_for_trigger(self, trigger):
        if self._get_vibes([trigger]):
            return True
        return False

    def pattern_exists_for_trigger(self, trigger):
        return self.vibe_exists_for_trigger(trigger)

    def vibe_for_trigger_created_within_seconds(self, trigger, seconds):
        return len([vibe.creation_time > self.current_time - seconds for vibe in self._get_vibes([trigger])]) > 0

    def pattern_for_trigger_created_within_seconds(self, trigger, seconds):
        return self.vibe_for_trigger_created_within_seconds(trigger, seconds)

    def count_vibes_for_trigger(self, trigger):
        return len(self._get_vibes([trigger]))

    def count_patterns_for_trigger(self, trigger):
        return self.count_vibes_for_trigger(trigger)

    def _get_total_intensity(self, triggers=None):
        total_intensity = 0
        for vibe in self._get_vibes(triggers):
            intensity = vibe.get_intensity(self.current_time)
            if intensity == -1:
                self._remove_vibe(vibe)
            else:
                total_intensity += intensity
        return total_intensity

    async def _update_intensity_for_devices(self, devices):
        for device in devices:
            try:
                # Send new intensity to every actuator within the device
                actuator_intensities = []
                for actuator in device.actuators:

                    # Set actuator intensity to the closest step supported by that actuator, and limit it to the user-defined max intensity
                    actuator_min_intensity_step = 1 / actuator.step_count
                    actuator_max_intensity = round_value_to_nearest_step(MAX_VIBE_INTENSITY,
                                                                         actuator_min_intensity_step)
                    while actuator_max_intensity > MAX_VIBE_INTENSITY:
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
                print(intensity_string)

            except Exception as device_intensity_update_error:
                print(f"Stopping {device.name} due to an error while altering its vibration.")
                print(device_intensity_update_error)
                await device.stop()

    def print_active_triggers(self):
        active_triggers = []
        for trigger, vibes in self.vibes.items():
            trigger_quantity = len(vibes)
            # Trigger quantity should never be less than 1, because any time the last vibe for a trigger is removed, that trigger is also removed.
            active_triggers.append(trigger if trigger_quantity == 1 else f"{trigger} (x{trigger_quantity})")
        if active_triggers:
            # TODO: Break into two indented lines if line length > width of debug window
            print(f"  {', '.join(active_triggers)}")

    async def update(self, current_time):
        if self.stopped:
            if self.current_intensity != 0:
                await self.stop_all_devices()
            return
        self.current_time = current_time
        latest_intensity = self._get_total_intensity()
        if SCALE_ALL_INTENSITIES_BY_MAX_INTENSITY:
            latest_intensity *= MAX_VIBE_INTENSITY
        latest_intensity = abs(round(latest_intensity, 4))
        if self.current_intensity != latest_intensity:
            self.current_intensity = latest_intensity
            latest_clamped_intensity = clamp_value(self.current_intensity, MAX_VIBE_INTENSITY, value_name="intensity")
            print(f"Updated intensity: {self.current_intensity}" + (
                "" if self.current_intensity == latest_clamped_intensity else f" ({latest_clamped_intensity})"))
            if self.real_intensity != latest_clamped_intensity:
                self.real_intensity = latest_clamped_intensity
                self.print_active_triggers()
                await self._update_intensity_for_devices(get_devices())

                window["-CURRENT_INTENSITY-"].update(str(int(self.current_intensity * 100)) + (
                    "%" if self.current_intensity == self.real_intensity else f"% (max {int(MAX_VIBE_INTENSITY * 100)}%)"))
                if BEEP_ENABLED:
                    winsound.Beep(int(1000 + (self.real_intensity * 5000)), 20)
