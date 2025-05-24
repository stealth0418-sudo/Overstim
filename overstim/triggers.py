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

import collections
import enum
import itertools
import json
from collections.abc import Iterator
from typing import NamedTuple

from .utils import Pattern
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
    enabled: bool = True

    def serialize(self) -> str:
        response_dict = self._asdict()
        return json.dumps(response_dict)

    @classmethod
    def deserialize(cls, json_str: str) -> 'Response':
        response_dict = json.loads(json_str)
        return cls(**response_dict)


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

    def __init__(self) -> None:
        self._responses: dict[Hero2, dict[Trigger, Response]] = collections.defaultdict(dict)

    @property
    def all_triggers(self) -> list[tuple[Hero2, Trigger, Response | None]]:
        result = []
        for hero in Hero2:
            for trigger in itertools.chain(self.TRIGGERS_SPECIFIC.get(hero, []), self.TRIGGERS_GENERIC):
                response = self.get_response(hero, trigger)
                result.append((hero, trigger, response))
        return result

    def hero_triggers(self, hero: Hero2) -> Iterator[tuple[Trigger, bool, Response]]:
        for trigger, response in self._responses[hero].items():
            if response.enabled:
                conditional = trigger in self.TRIGGERS_CONDITIONAL
                yield trigger, conditional, response

    def get_response(self, hero: Hero2, trigger: Trigger) -> Response | None:
        return self._responses[hero].get(trigger, None)

    def set_response(self, hero: Hero2, trigger: Trigger, response: Response | None) -> None:
        if response is not None:
            self._responses[hero][trigger] = response
        elif trigger in self._responses[hero].keys():
            del self._responses[hero][trigger]
