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
from collections.abc import Iterator, MutableMapping
from typing import NamedTuple

from .utils import Pattern, Vibration
from .heroes import Hero2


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


class Response(NamedTuple):
    pattern: Pattern
    loop_count: int | None = None
    total_duration: float | None = None

    @property
    def vibe_str(self) -> str:
        if not self.pattern:
            return "Error: Pattern empty"
        if self.total_duration is not None:
            return f"{self.pattern[0].intensity * 100:.0f}%"
        return ", ".join(str(vibration) for vibration in self.pattern)

    @property
    def duration_str(self) -> str:
        if self.total_duration is not None:
            return f"{self.total_duration:.1f} seconds"
        if self.loop_count:
            return f"{self.loop_count} loops"
        return ""

    def serialize(self) -> str:
        response_dict = self._asdict()
        response_dict["pattern"] = [vibration._asdict() for vibration in self.pattern]
        return json.dumps(response_dict)

    @classmethod
    def deserialize(cls, json_str: str) -> "Response":
        response_dict = json.loads(json_str)
        return cls(pattern=[Vibration(intensity=vibration_dict["intensity"],
                                      duration=vibration_dict["duration"])
                            for vibration_dict in response_dict["pattern"]],
                   loop_count=response_dict["loop_count"],
                   total_duration=response_dict["total_duration"])


class TriggerConfig:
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
        Trigger.HACKED_BY_SOMBRA,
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

    def __init__(self, responses: MutableMapping[Hero2, MutableMapping[Trigger, Response]]) -> None:
        self.responses = responses

    @classmethod
    def hero_triggers2(cls, hero: Hero2) -> Iterator[Trigger]:
        yield from cls.TRIGGERS_SPECIFIC.get(hero, [])
        yield from cls.TRIGGERS_GENERIC

    def hero_triggers(self, hero: Hero2) -> Iterator[tuple[Trigger, bool, Response]]:
        for trigger, response in self.responses[hero].items():
            if response.enabled:
                conditional = trigger in self.TRIGGERS_CONDITIONAL
                yield trigger, conditional, response
