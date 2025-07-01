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

from .utils import format_enum, format_float, Trigger2, Hero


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


class Trigger(NamedTuple):
    enum: Trigger2
    templates: list[str]
    default_response: Response
    conditional: bool = False


TRIGGERS_GENERIC: list[Trigger] = [
    Trigger(
        enum=Trigger2.ELIMINATION,
        templates=["elimination"],
        default_response=Response(
            type=ResponseType.CONSTANT,
            intensity=0.3,
            duration=6.0)),
    Trigger(
        enum=Trigger2.ASSIST,
        templates=["assist"],
        default_response=Response(
            type=ResponseType.CONSTANT,
            intensity=0.2,
            duration=3.0)),
    Trigger(
        enum=Trigger2.SAVE,
        templates=["save"],
        default_response=Response(
            type=ResponseType.CONSTANT,
            intensity=0.5,
            duration=4.0)),
    Trigger(
        enum=Trigger2.HACKED_BY_SOMBRA,
        templates=["hacked"],
        default_response=Response(
            type=ResponseType.SILENCE,
            pattern=Pattern([Vibration(1.0, 0.5), Vibration(0.3, 0.5), Vibration(0.6, 0.5), Vibration(0.3, 0.25),
                             Vibration(1.0, 0.75), Vibration(0.0, 0.25), Vibration(1.0, 0.5), Vibration(0.0, 0.25),
                             Vibration(0.6, 0.5), Vibration(0.3, 0.5), Vibration(1.0, 0.5)])),
        conditional=True),
    Trigger(
        enum=Trigger2.BEAMED_BY_MERCY,
        templates=["being_beamed"],
        default_response=Response(
            type=ResponseType.CONSTANT,
            intensity=0.3),
        conditional=True),
    Trigger(
        enum=Trigger2.ORBED_BY_ZENYATTA,
        templates=["being_orbed"],
        default_response=Response(
            type=ResponseType.CONSTANT,
            intensity=0.3),
        conditional=True),
    Trigger(
        enum=Trigger2.OVERTIME,
        templates=["overtime"],
        default_response=Response(
            type=ResponseType.PATTERN,
            pattern=Pattern([Vibration(0.4, 0.5), Vibration(0.2, 1.0)])),
        conditional=True),
    Trigger(
        enum=Trigger2.VICTORY,
        templates=["victory"],
        default_response=Response(
            type=ResponseType.PATTERN,
            pattern=Pattern([Vibration(1.0, 0.5), Vibration(0.5, 0.5)]),
            pattern_loop=7)),
    Trigger(
        enum=Trigger2.DEFEAT,
        templates=["defeat"],
        default_response=Response(
            type=ResponseType.PATTERN,
            pattern=Pattern([Vibration(0.5, 0.5), Vibration(0.2, 0.5)]),
            pattern_loop=7)),
    Trigger(
        enum=Trigger2.ENDORSEMENT_RECEIVED,
        templates=["endorsement"],
        default_response=Response(
            type=ResponseType.PATTERN,
            pattern=Pattern([Vibration(1.0, 0.1), Vibration(0.0, 0.1), Vibration(1.0, 0.1), Vibration(0.0, 0.1),
                             Vibration(1.0, 3.5)]))),
    Trigger(
        enum=Trigger2.KILLCAM,
        templates=["killcam"],
        default_response=Response(
            type=ResponseType.SILENCE),
        conditional=True),
    Trigger(
        enum=Trigger2.SPECTATING,
        templates=["death_spec"],
        default_response=Response(
            type=ResponseType.SILENCE),
        conditional=True),
]

TRIGGERS_SPECIFIC: dict[Hero, list[Trigger]] = {
    Hero.MERCY: [
        Trigger(
            enum=Trigger2.RESURRECT,
            templates=["mercy_resurrect_cd", "save"],
            default_response=Response(
                type=ResponseType.CONSTANT,
                intensity=1.0,
                duration=8.0)),
        Trigger(
            enum=Trigger2.RESURRECT_CANCELLED,
            templates=["mercy_resurrect_cd"],
            default_response=Response(
                type=ResponseType.CONSTANT,
                intensity=0.5,
                duration=8.0)),
        Trigger(
            enum=Trigger2.FLASH_HEAL,
            templates=["mercy_flash_heal"],
            default_response=Response(
                type=ResponseType.CONSTANT,
                intensity=1.0,
                duration=0.5)),
        Trigger(
            enum=Trigger2.HEAL_BEAM,
            templates=["mercy_heal_beam"],
            default_response=Response(
                type=ResponseType.CONSTANT,
                intensity=0.15,
                disconnect_buffer_secs=0.3),
            conditional=True),
        Trigger(
            enum=Trigger2.DAMAGE_BEAM,
            templates=["mercy_damage_beam"],
            default_response=Response(
                type=ResponseType.CONSTANT,
                intensity=0.2,
                disconnect_buffer_secs=0.3),
            conditional=True),
    ],
    Hero.KIRIKO: [
        Trigger(
            enum=Trigger2.SUZU_WITH_SAVE,
            templates=["kiriko_suzu", "save"],
            default_response=Response(
                type=ResponseType.CONSTANT,
                intensity=1.0,
                duration=8.0)),
        Trigger(
            enum=Trigger2.SWIFT_STEP,
            templates=["kiriko_swift_step"],
            default_response=Response(
                type=ResponseType.CONSTANT,
                intensity=1.0,
                duration=0.5)),
    ],
    Hero.JUNO: [
        Trigger(
            enum=Trigger2.GLIDE_BOOST,
            templates=["juno_glide_boost"],
            default_response=Response(
                type=ResponseType.PATTERN,
                duration=4.0,
                pattern=Pattern(
                    [Vibration(0.10, 0.8), Vibration(0.15, 0.8), Vibration(0.20, 0.8), Vibration(0.25, 10.0)])),
            conditional=True),
        Trigger(
            enum=Trigger2.PULSAR_TORPEDOES_LOCK,
            templates=["juno_pulsar_torpedoes"],
            default_response=Response(
                type=ResponseType.PATTERN,
                pattern=Pattern([Vibration(0.15, 0.5), Vibration(0.20, 0.5), Vibration(0.25, 0.5), Vibration(0.30, 0.5),
                                 Vibration(0.35, 0.5), Vibration(0.40, 0.5), Vibration(0.45, 0.5),
                                 Vibration(0.50, 10.0)]),
                disconnect_buffer_secs=0.37),
            conditional=True),
        Trigger(
            enum=Trigger2.PULSAR_TORPEDOES_FIRE,
            templates=["juno_pulsar_torpedoes_fire"],
            default_response=Response(
                type=ResponseType.CONSTANT,
                intensity=1.0,
                duration=1.3)),
    ],
    Hero.LUCIO: [
        Trigger(
            enum=Trigger2.HEALING_SONG,
            templates=["lucio_heal"],
            default_response=Response(
                type=ResponseType.CONSTANT,
                intensity=0.15,
                disconnect_buffer_secs=0.2),
            conditional=True),
        Trigger(
            enum=Trigger2.SPEED_SONG,
            templates=["lucio_speed"],
            default_response=Response(
                type=ResponseType.CONSTANT,
                intensity=0.3,
                disconnect_buffer_secs=0.2),
            conditional=True),
    ],
    Hero.ZENYATTA: [
        Trigger(
            enum=Trigger2.HARMONY_ORB,
            templates=["zenyatta_harmony"],
            default_response=Response(
                type=ResponseType.CONSTANT,
                intensity=0.15,
                disconnect_buffer_secs=0.9),
            conditional=True),
        Trigger(
            enum=Trigger2.DISCORD_ORB,
            templates=["zenyatta_discord"],
            default_response=Response(
                type=ResponseType.CONSTANT,
                intensity=0.2,
                disconnect_buffer_secs=0.9),
            conditional=True),
    ]
}


def hero_triggers(hero: Hero) -> Iterator[Trigger]:
    yield from TRIGGERS_SPECIFIC.get(hero, [])
    yield from TRIGGERS_GENERIC
