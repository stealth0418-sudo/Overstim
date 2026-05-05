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

from ..model import Template, ResponseType, Vibration, Pattern, Response, Trigger
from .base import GameConfig

# Placeholder Valorant agents - to be extended with game-specific templates and triggers
HEROES: dict[str, str] = {
    "astra": "Astra",
    "breach": "Breach",
    "brimstone": "Brimstone",
    "chamber": "Chamber",
    "cypher": "Cypher",
    "fade": "Fade",
    "gekko": "Gekko",
    "harbor": "Harbor",
    "iso": "Iso",
    "jett": "Jett",
    "kayo": "KAY/O",
    "killjoy": "Killjoy",
    "neon": "Neon",
    "omen": "Omen",
    "phoenix": "Phoenix",
    "raze": "Raze",
    "reyna": "Reyna",
    "sage": "Sage",
    "skye": "Skye",
    "somen": "Somen",
    "viper": "Viper",
    "yoru": "Yoru",
}

TEMPLATES: list[Template] = [
    # Placeholder templates - these need to be populated with Valorant-specific UI elements
    Template(
        name="elimination",
        points=(),
        detect_multiple=True,
        threshold=0.87,
        match_inverted=True),
    Template(
        name="assist",
        points=(),
        detect_multiple=True,
        threshold=0.87,
        match_inverted=True),
    Template(
        name="spike_planted",
        points=(),
        threshold=0.85),
    Template(
        name="spike_defused",
        points=(),
        threshold=0.85),
]

TRIGGERS: list[Trigger] = [
    # Placeholder triggers - to be customized for Valorant gameplay
    Trigger(
        name="Elimination",
        setting="elimination",
        hero="",
        templates=("elimination",),
        conditional=False,
        expiry_secs=2.8,
        default_enabled=True,
        default_response=Response(
            type=ResponseType.CONSTANT,
            intensity=0.3,
            duration=6.0)),
    Trigger(
        name="Assist",
        setting="assist",
        hero="",
        templates=("assist",),
        conditional=False,
        expiry_secs=2.8,
        default_enabled=True,
        default_response=Response(
            type=ResponseType.CONSTANT,
            intensity=0.2,
            duration=3.0)),
    Trigger(
        name="Spike Planted",
        setting="spike_planted",
        hero="",
        templates=("spike_planted",),
        conditional=True,
        expiry_secs=0.0,
        default_enabled=True,
        default_response=Response(
            type=ResponseType.PATTERN,
            pattern=Pattern([Vibration(0.5, 0.2), Vibration(0.0, 0.1), Vibration(0.5, 0.2)]))),
    Trigger(
        name="Spike Defused",
        setting="spike_defused",
        hero="",
        templates=("spike_defused",),
        conditional=True,
        expiry_secs=0.0,
        default_enabled=True,
        default_response=Response(
            type=ResponseType.PATTERN,
            pattern=Pattern([Vibration(1.0, 0.1), Vibration(0.0, 0.1), Vibration(1.0, 0.1)]))),
]

TRIGGER_START = Trigger(
    name="Start",
    setting="START",
    hero="",
    templates=(),
    conditional=False,
    expiry_secs=0.0,
    default_enabled=True,
    default_response=Response(
        type=ResponseType.PATTERN,
        pattern=Pattern([Vibration(0.5, 0.1), Vibration(0.0, 0.15), Vibration(0.5, 0.1)])))

TRIGGERS_HERO_DICT: dict[str, list[Trigger]] = {
    hero: [trigger for trigger in TRIGGERS
           if not trigger.hero or trigger.hero == hero]
    for hero in list(HEROES.keys()) + [""]}

# Export the GameConfig
CONFIG = GameConfig(
    name="Valorant",
    heroes=HEROES,
    templates=TEMPLATES,
    triggers=TRIGGERS,
    triggers_hero_dict=TRIGGERS_HERO_DICT,
    start_trigger=TRIGGER_START,
)
