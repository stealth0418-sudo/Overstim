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

import enum
import json
from typing import NamedTuple

from .utils import format_enum, format_float


# TEMPLATE #############################################################################################################

class Corner(enum.Enum):
    TOP_LEFT = 1
    TOP_RIGHT = 2
    BOTTOM_LEFT = 3
    BOTTOM_RIGHT = 4
    CENTER = 5


class Template(NamedTuple):
    name: str
    corner: Corner = Corner.TOP_LEFT
    points_px: tuple[tuple[int, int], ...] = ()
    add_size_px: tuple[int, int] = (0, 0)
    detect_multiple: bool = False
    threshold: float = 0.9
    color_check: float | None = None


# RESPONSE #############################################################################################################

class ResponseType(enum.Enum):
    CONSTANT = 1
    PATTERN = 2
    SILENCE = 3


class Vibration(NamedTuple):
    intensity: float
    duration: float

    def __str__(self) -> str:
        return f"{self.intensity * 100:.0f}% {format_float(self.duration)}s"

    @classmethod
    def from_str(cls, value: str) -> "Vibration":
        parts = value.split(" ")
        parts = [part.strip().strip("%s") for part in parts]
        parts = [part for part in parts if part]
        return cls(intensity=float(parts[0]) / 100.0,
                   duration=float(parts[1]))


class Pattern(list[Vibration]):
    def __str__(self) -> str:
        return ', '.join(str(vibration) for vibration in self)

    @classmethod
    def from_str(cls, value: str) -> "Pattern":
        pattern = cls()
        for part in value.split(","):
            part = part.strip()
            if part:
                pattern.append(Vibration.from_str(part))
        return pattern

    @property
    def short_str(self) -> str:
        max_items = 2
        text = " ".join(f"{vibration.intensity * 100:.0f}%" for vibration in self[:max_items])
        if len(self) > max_items:
            text += " ..."
        return text

    @property
    def duration(self) -> float:
        return sum(vibration.duration for vibration in self)


class Response(NamedTuple):
    type: ResponseType = ResponseType.CONSTANT
    intensity: float = 0.1
    duration: float = 1.0
    pattern: Pattern = Pattern()
    pattern_loop: int = 1
    disconnect_buffer_secs: float = 0.0

    def __str__(self) -> str:
        response_dict = self._asdict()
        response_dict["type"] = self.type.name
        response_dict["pattern"] = [vibration._asdict() for vibration in self.pattern]
        return json.dumps(response_dict)

    @classmethod
    def from_str(cls, value: str, default: "Response") -> "Response":
        response_dict = json.loads(value)
        pattern = Pattern(Vibration(intensity=vibration_dict["intensity"],
                                    duration=vibration_dict["duration"])
                          for vibration_dict in response_dict["pattern"])
        response = cls(
            type=ResponseType[response_dict["type"]] if "type" in response_dict else default.type,
            intensity=response_dict.get("intensity", default.intensity),
            duration=response_dict.get("duration", default.duration),
            pattern=pattern,
            pattern_loop=response_dict.get("pattern_loop", default.pattern_loop),
            disconnect_buffer_secs=response_dict.get("disconnect_buffer_secs", default.disconnect_buffer_secs))
        response.validate()
        return response

    @property
    def vibe_str(self) -> str:
        if self.type is ResponseType.CONSTANT:
            return f"{self.intensity * 100:.0f}%"
        if self.type is ResponseType.PATTERN:
            return self.pattern.short_str
        if self.type is ResponseType.SILENCE:
            return format_enum(self.type)
        return ""

    @property
    def duration_str(self) -> str:
        if self.type in [ResponseType.CONSTANT, ResponseType.SILENCE]:
            return f"{format_float(self.duration)} secs"
        if self.type is ResponseType.PATTERN:
            return f"{self.pattern_loop} loops"
        return ""

    def validate(self) -> None:
        if self.type is ResponseType.PATTERN:
            assert self.pattern.duration > 0.0, "The pattern is empty or too short."

    def get_intensity(self, timestamp: float, unlimited: bool) -> float | None:
        if self.type is ResponseType.CONSTANT:
            if timestamp < self.duration or unlimited:
                return self.intensity
        if self.type is ResponseType.PATTERN:
            pattern_duration = self.pattern.duration
            repetition, position = divmod(timestamp, pattern_duration)
            if repetition < self.pattern_loop or unlimited:
                split = 0.0
                for vibration in self.pattern:
                    if split + vibration.duration > position:
                        return vibration.intensity
                    split += vibration.duration
        if self.type is ResponseType.SILENCE:
            if timestamp < self.duration or unlimited:
                return -1.0
        return None


# TRIGGER ##############################################################################################################

class Hero(enum.Enum):
    MERCY = 1
    JUNO = 2
    KIRIKO = 3
    LUCIO = 4
    ZENYATTA = 5
    BRIGITTE = 6
    BAPTISTE = 7
    OTHER = 5


class Trigger2(enum.Enum):
    ELIMINATION = 1
    ASSIST = 2
    SAVE = 3
    HACKED_BY_SOMBRA = 4
    BEAMED_BY_MERCY = 5
    ORBED_BY_ZENYATTA = 6
    ENDORSEMENT_RECEIVED = 7
    OVERTIME = 8
    VICTORY = 9
    DEFEAT = 10
    KILLCAM = 11
    SPECTATING = 12
    RESURRECT = 13
    RESURRECT_CANCELLED = 14
    FLASH_HEAL = 15
    HEAL_BEAM = 16
    DAMAGE_BEAM = 17
    SUZU_WITH_SAVE = 18
    SWIFT_STEP = 19
    GLIDE_BOOST = 20
    PULSAR_TORPEDOES_LOCK = 21
    PULSAR_TORPEDOES_FIRE = 22
    HEALING_SONG = 23
    SPEED_SONG = 24
    HARMONY_ORB = 25
    DISCORD_ORB = 26


class Trigger(NamedTuple):
    name: str
    enum: Trigger2
    hero: Hero | None
    template: str
    automatic: bool
    conditional: bool
    default_response: Response
