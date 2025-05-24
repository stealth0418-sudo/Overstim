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

import configparser
import enum
import json
import logging
from collections.abc import Sequence
from typing import NamedTuple


class Vibration(NamedTuple):
    intensity: float
    duration: float

    def __str__(self) -> str:
        return f"{self.intensity * 100:.0f}% {self.duration:.1f}s"


type Pattern = Sequence[Vibration]


def clamp_value(value: float, max_value: float, min_value: float = 0, value_name: str = "value") -> float:
    if value > max_value:
        value = max_value
    elif value < min_value:
        logging.info(f"Tried to set {value_name} to {value} but it cannot be lower than {min_value}. "
                     f"Setting it to {min_value}.")
        value = min_value
    return value


def round_value_to_nearest_step(value: float, step: float) -> float:
    digits_to_round_to = len(str(float(step)).split(".")[1])
    return round(step * round(value / step, 0), digits_to_round_to)



class ConfigReader:
    def __init__(self, config_file: str, config_default_file: str) -> None:
        try:
            config_parser = configparser.ConfigParser()
            config_parser.read(config_file)
            self.exception = None
        except Exception as e:
            config_parser = configparser.ConfigParser()
            config_parser.read(config_default_file)
            self.exception = e
        config = config_parser["OverStim"]

        # Common settings
        self.MAX_VIBE_INTENSITY = clamp_value(
            config.getfloat("MAX_VIBE_INTENSITY"), 1, value_name="MAX_VIBE_INTENSITY")

        # All-hero settings
        self.VIBE_FOR_ELIM = config.getboolean("VIBE_FOR_ELIM")
        self.ELIM_VIBE_INTENSITY = config.getfloat("ELIM_VIBE_INTENSITY")
        self.ELIM_VIBE_DURATION = config.getfloat("ELIM_VIBE_DURATION")
        self.VIBE_FOR_ASSIST = config.getboolean("VIBE_FOR_ASSIST")
        self.ASSIST_VIBE_INTENSITY = config.getfloat("ASSIST_VIBE_INTENSITY")
        self.ASSIST_VIBE_DURATION = config.getfloat("ASSIST_VIBE_DURATION")
        self.VIBE_FOR_SAVE = config.getboolean("VIBE_FOR_SAVE")
        self.SAVE_VIBE_INTENSITY = config.getfloat("SAVE_VIBE_INTENSITY")
        self.SAVE_VIBE_DURATION = config.getfloat("SAVE_VIBE_DURATION")
        self.HACKED_EVENT = config.getint("HACKED_EVENT")
        self.HACKED_PATTERN = [Vibration(intensity, duration) for intensity, duration in
                               json.loads(config.get("HACKED_PATTERN"))]
        self.VIBE_FOR_BEING_BEAMED = config.getboolean("VIBE_FOR_BEING_BEAMED")
        self.BEING_BEAMED_VIBE_INTENSITY = config.getfloat("BEING_BEAMED_VIBE_INTENSITY")
        self.VIBE_FOR_BEING_ORBED = config.getboolean("VIBE_FOR_BEING_ORBED")
        self.BEING_ORBED_VIBE_INTENSITY = config.getfloat("BEING_ORBED_VIBE_INTENSITY")

        # Juno settings
        self.JUNO_VIBE_FOR_GLIDE_BOOST = config.getboolean("JUNO_VIBE_FOR_GLIDE_BOOST")
        self.JUNO_GLIDE_BOOST_PATTERN = [Vibration(intensity, duration) for intensity, duration in
                                         json.loads(config.get("JUNO_GLIDE_BOOST_PATTERN"))]
        self.JUNO_VIBE_FOR_PULSAR_TORPEDOES = config.getboolean("JUNO_VIBE_FOR_PULSAR_TORPEDOES")
        self.JUNO_PULSAR_TORPEDOES_PATTERN = [Vibration(intensity, duration) for intensity, duration in
                                              json.loads(config.get("JUNO_PULSAR_TORPEDOES_PATTERN"))]
        self.JUNO_PULSAR_TORPEDOES_FIRING_INTENSITY = config.getfloat("JUNO_PULSAR_TORPEDOES_FIRING_INTENSITY")

        # Lucio settings
        self.LUCIO_VIBE_FOR_HEALING_SONG = config.getboolean("LUCIO_VIBE_FOR_HEALING_SONG")
        self.LUCIO_HEALING_SONG_PATTERN = [Vibration(intensity, duration) for intensity, duration in
                                           json.loads(config.get("LUCIO_HEALING_SONG_PATTERN"))]
        self.LUCIO_VIBE_FOR_SPEED_SONG = config.getboolean("LUCIO_VIBE_FOR_SPEED_SONG")
        self.LUCIO_SPEED_SONG_PATTERN = [Vibration(intensity, duration) for intensity, duration in
                                         json.loads(config.get("LUCIO_SPEED_SONG_PATTERN"))]

        # Mercy settings
        self.MERCY_VIBE_FOR_RESURRECT = config.getboolean("MERCY_VIBE_FOR_RESURRECT")
        self.MERCY_RESURRECT_VIBE_INTENSITY = config.getfloat("MERCY_RESURRECT_VIBE_INTENSITY")
        self.MERCY_RESURRECT_VIBE_DURATION = config.getfloat("MERCY_RESURRECT_VIBE_DURATION")
        self.MERCY_VIBE_FOR_HEAL_BEAM = config.getboolean("MERCY_VIBE_FOR_HEAL_BEAM")
        self.MERCY_HEAL_BEAM_VIBE_INTENSITY = config.getfloat("MERCY_HEAL_BEAM_VIBE_INTENSITY")
        self.MERCY_VIBE_FOR_DAMAGE_BEAM = config.getboolean("MERCY_VIBE_FOR_DAMAGE_BEAM")
        self.MERCY_DAMAGE_BEAM_VIBE_INTENSITY = config.getfloat("MERCY_DAMAGE_BEAM_VIBE_INTENSITY")

        # Zenyatta settings
        self.ZEN_VIBE_FOR_HARMONY_ORB = config.getboolean("ZEN_VIBE_FOR_HARMONY_ORB")
        self.ZEN_HARMONY_ORB_VIBE_INTENSITY = config.getfloat("ZEN_HARMONY_ORB_VIBE_INTENSITY")
        self.ZEN_VIBE_FOR_DISCORD_ORB = config.getboolean("ZEN_VIBE_FOR_DISCORD_ORB")
        self.ZEN_DISCORD_ORB_VIBE_INTENSITY = config.getfloat("ZEN_DISCORD_ORB_VIBE_INTENSITY")

        # Debug options
        self.EMERGENCY_STOP_KEY_COMBO = config.get("EMERGENCY_STOP_KEY_COMBO")
        self.SCALE_ALL_INTENSITIES_BY_MAX_INTENSITY = config.getboolean("SCALE_ALL_INTENSITIES_BY_MAX_INTENSITY")
        self.CONTINUOUS_SCANNING = config.getboolean("CONTINUOUS_SCANNING")
        self.EXCLUDED_DEVICE_NAMES = json.loads(config.get("EXCLUDED_DEVICE_NAMES"))
        self.USING_INTIFACE = config.getboolean("USING_INTIFACE")
        self.WEBSOCKET_ADDRESS = config.get("WEBSOCKET_ADDRESS")
        self.WEBSOCKET_PORT = config.get("WEBSOCKET_PORT")
        self.GPU_ID = config.getint("GPU_ID") if "GPU_ID" in config else 0
        self.MONITOR_ID = config.getint("MONITOR_ID") if "MONITOR_ID" in config else 0
        self.MAX_REFRESH_RATE = config.getint("MAX_REFRESH_RATE")
        self.DEAD_REFRESH_RATE = config.getfloat("DEAD_REFRESH_RATE")
        self.LUCIO_CROSSFADE_BUFFER = config.getint("LUCIO_CROSSFADE_BUFFER")
        self.MERCY_BEAM_DISCONNECT_BUFFER = config.getint("MERCY_BEAM_DISCONNECT_BUFFER")
        self.ZEN_ORB_DISCONNECT_BUFFER = config.getint("ZEN_ORB_DISCONNECT_BUFFER")

        # Log config options
        attributes = ", ".join(f"{key}={value}" for key, value in vars(self).items())
        logging.info(f'Config "{config_file}": {attributes}')


def format_enum(enum_: enum.Enum) -> str:
    return " ".join(word.capitalize() for word in enum_.name.split("_"))
