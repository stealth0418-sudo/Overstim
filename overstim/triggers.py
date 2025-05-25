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
from collections.abc import Iterator
from typing import NamedTuple

from .heroes import Hero2
from .utils import format_enum


class Trigger(enum.Enum):
    ELIMINATION = 1
    ASSIST = 2
    SAVE = 3
    HACKED_BY_SOMBRA = 4
    BEAMED_BY_MERCY = 5
    ORBED_BY_ZENYATTA = 6
    RESURRECT = 7
    HEAL_BEAM = 8
    DAMAGE_BEAM = 9
    GLIDE_BOOST = 10
    PULSAR_TORPEDOES_LOCK = 11
    PULSAR_TORPEDOES_FIRE = 12
    HEALING_SONG = 13
    SPEED_SONG = 14
    HARMONY_ORB = 15
    DISCORD_ORB = 16


TRIGGERS_GENERIC: list[Trigger] = [
    Trigger.ELIMINATION,
    Trigger.ASSIST,
    Trigger.SAVE,
    Trigger.HACKED_BY_SOMBRA,
    Trigger.BEAMED_BY_MERCY,
    Trigger.ORBED_BY_ZENYATTA,
]


TRIGGERS_SPECIFIC: dict[Hero2, list[Trigger]] = {
    Hero2.MERCY: [
        Trigger.RESURRECT,
        Trigger.HEAL_BEAM,
        Trigger.DAMAGE_BEAM,
    ],
    Hero2.JUNO: [
        Trigger.GLIDE_BOOST,
        Trigger.PULSAR_TORPEDOES_LOCK,
        Trigger.PULSAR_TORPEDOES_FIRE,
    ],
    Hero2.LUCIO: [
        Trigger.HEALING_SONG,
        Trigger.SPEED_SONG,
    ],
    Hero2.ZENYATTA: [
        Trigger.HARMONY_ORB,
        Trigger.DISCORD_ORB,
    ],
}


TRIGGERS_CONDITIONAL = {
    Trigger.BEAMED_BY_MERCY,
    Trigger.ORBED_BY_ZENYATTA,
    Trigger.HEAL_BEAM,
    Trigger.DAMAGE_BEAM,
    Trigger.PULSAR_TORPEDOES_LOCK,
    Trigger.PULSAR_TORPEDOES_FIRE,
    Trigger.HEALING_SONG,
    Trigger.SPEED_SONG,
    Trigger.HARMONY_ORB,
    Trigger.DISCORD_ORB,
}


def hero_triggers(hero: Hero2) -> Iterator[Trigger]:
    yield from TRIGGERS_SPECIFIC.get(hero, [])
    yield from TRIGGERS_GENERIC


class ResponseType(enum.Enum):
    CONSTANT = 1
    PATTERN = 2
    SILENCE = 3


class Vibration(NamedTuple):
    intensity: float
    duration: float

    def __str__(self) -> str:
        return f"{self.intensity * 100:.0f}% {self.duration:.1f}s"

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
        assert pattern, "Pattern is empty"
        return pattern

    @property
    def short_str(self) -> str:
        max_items = 2
        text = " ".join(f"{vibration.intensity * 100:.0f}%" for vibration in self[:max_items])
        if len(self) > max_items:
            text += " ..."
        return text


class Response(NamedTuple):
    type: ResponseType
    constant: float
    duration: float
    pattern: Pattern
    pattern_loop: int

    def __str__(self) -> str:
        response_dict = self._asdict()
        response_dict["type"] = self.type.name
        response_dict["pattern"] = [vibration._asdict() for vibration in self.pattern]
        return json.dumps(response_dict)

    @classmethod
    def from_str(cls, value: str) -> "Response":
        response_dict = json.loads(value)
        pattern = Pattern(Vibration(intensity=vibration_dict["intensity"],
                                    duration=vibration_dict["duration"])
                          for vibration_dict in response_dict["pattern"])
        assert pattern, "Pattern is empty"
        return cls(type=ResponseType[response_dict["type"]],
                   constant=response_dict["constant"],
                   duration=response_dict["duration"],
                   pattern=pattern,
                   pattern_loop=response_dict["pattern_loop"])

    @property
    def vibe_str(self) -> str:
        if self.type is ResponseType.CONSTANT:
            return f"{self.constant * 100:.0f}%"
        if self.type is ResponseType.PATTERN:
            return self.pattern.short_str
        if self.type is ResponseType.SILENCE:
            return format_enum(self.type)
        return ""

    @property
    def duration_str(self) -> str:
        if self.type in [ResponseType.CONSTANT, ResponseType.SILENCE]:
            return f"{self.duration:.1f} secs"
        if self.type is ResponseType.PATTERN:
            return f"{self.pattern_loop} loops"
        return ""
