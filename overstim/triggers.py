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
import json
import typing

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
    PULSAR_TORPEDOES = 11
    HEALING_SONG = 12
    SPEED_SONG = 13
    HARMONY_ORB = 14
    DISCORD_ORB = 15


TRIGGERS: dict[Hero2 | None, list[Trigger]] = {
    None: [
        Trigger.ELIMINATION,
        Trigger.ASSIST,
        Trigger.SAVE,
        Trigger.HACKED_BY_SOMBRA,
        Trigger.BEAMED_BY_MERCY,
        Trigger.ORBED_BY_ZENYATTA,
    ],
    Hero2.MERCY: [
        Trigger.RESURRECT,
        Trigger.HEAL_BEAM,
        Trigger.DAMAGE_BEAM,
    ],
    Hero2.JUNO: [
        Trigger.GLIDE_BOOST,
        Trigger.PULSAR_TORPEDOES,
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


class Response(typing.NamedTuple):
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
    def __init__(self) -> None:
        self.triggers: dict[Hero2 | None, dict[Trigger, Response]] = collections.defaultdict(dict)

    def get_all_triggers(self) -> list[tuple[str, str, str]]:
        all_triggers = []
        for hero, triggers in self.triggers.items():
            for trigger, vibe in triggers.items():
                all_triggers.append((
                    hero.name if hero is not None else "All heroes",
                    trigger.name,
                    str(vibe)))
        return all_triggers
