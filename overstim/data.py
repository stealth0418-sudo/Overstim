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

import unicodedata

from .model import Reference, Point, Template, ResponseType, Vibration, Pattern, Response, Hero, Trigger


def normalize_hero_name(text: str) -> str:
    # Decompose characters (e.g. “é” → “e´”)
    normalized = unicodedata.normalize('NFKD', text)
    # Encode to ASCII, dropping anything that can’t be represented
    ascii_bytes = normalized.encode('ascii', 'ignore')
    ascii_text = ascii_bytes.decode('ascii')
    # Convert to snake case
    snake_case = (ascii_text.lower()
                  .replace(".", "")
                  .replace(":", "")
                  .replace(" ", "_"))
    # Done
    return snake_case


HEROES: list[str] = [
    'Ana',
    'Ashe',
    'Babtiste',
    'Bastion',
    'Brigitte',
    'Cassidy',
    'Doomfist',
    'D.Va',
    'Echo',
    'Freja',
    'Genji',
    'Hanzo',
    'Hazard',
    'Illari',
    'Junker Queen',
    'Junkrat',
    'Juno',
    'Kiriko',
    'Lifeweaver',
    'Lúcio',
    'Mauga',
    'Mei',
    'Mercy',
    'Moira',
    'Orisa',
    'Pharah',
    'Ramattra',
    'Reaper',
    'Reinhardt',
    'Roadhog',
    'Sigma',
    'Sojourn',
    'Soldier: 76',
    'Sombra',
    'Symmetra',
    'Torbjörn',
    'Tracer',
    'Venture',
    'Widowmaker',
    'Winston',
    'Wrecking Ball',
    'Wuyang',
    'Zarya',
    'Zenyatta',
]


TEMPLATES: list[Template] = [
    Template(
        name="elimination",
        points=(Point(833, 751, Reference.CENTER),
                Point(833, 786, Reference.CENTER),
                Point(833, 821, Reference.CENTER)),
        add_size_px=(100, 0),
        detect_multiple=True,
        threshold=0.87,
        enemy_ui_color_inverted=True),
    Template(
        name="assist",
        points=(Point(833, 751, Reference.CENTER),
                Point(833, 786, Reference.CENTER),
                Point(833, 821, Reference.CENTER)),
        add_size_px=(100, 0),
        detect_multiple=True,
        threshold=0.87,
        enemy_ui_color_inverted=True),
    Template(
        name="save",
        points=(Point(729, 751, Reference.CENTER),
                Point(729, 786, Reference.CENTER),
                Point(729, 821, Reference.CENTER)),
        add_size_px=(130, 0),
        detect_multiple=True,
        threshold=0.8,
        friendly_ui_color_inverted=True),
    Template(
        name="hacked",
        points=(Point(172, 860, Reference.LEFT),),
        low_priority=True),
    Template(
        name="being_beamed",
        points=(Point(461, 763, Reference.LEFT),)),
    Template(
        name="being_orbed",
        points=(Point(465, 760, Reference.LEFT),),
        add_size_px=(120, 0)),
    Template(
        name="ultimate",
        points=(Point(950, 912, Reference.CENTER),),
        threshold=0.75,
        low_priority=True),
    Template(
        name="endorsement",
        points=(Point(73, 936, Reference.LEFT),   # Main menu
                Point(73, 890, Reference.LEFT),   # Main menu, with chat
                Point(73, 616, Reference.LEFT),   # POTG
                Point(73, 570, Reference.LEFT)),  # POTG, with chat
        low_priority=True),
    Template(
        name="overtime",
        points=(Point(903, 39, Reference.CENTER),),
        add_size_px=(23, 0),
        threshold=0.6,
        low_priority=True),
    Template(
        name="victory",
        points=(Point(1059, 463, Reference.CENTER),),
        threshold=0.75,
        low_priority=True),
    Template(
        name="defeat",
        points=(Point(951, 464, Reference.CENTER),),
        threshold=0.75,
        low_priority=True),
    Template(
        name="killcam",
        points=(Point(874, 983, Reference.CENTER),),
        threshold=0.8,
        low_priority=True),
    Template(
        name="death_spec",
        points=(Point(1466, 63, Reference.RIGHT),),
        threshold=0.8,
        low_priority=True),
    Template(
        name="mercy_resurrect_cd",
        points=(Point(1581, 931, Reference.RIGHT),
                Point(1503, 928, Reference.RIGHT),),  # Moved by Flash Heal
        controller_offset=True,
        threshold=0.79),
    Template(
        name="mercy_resurrect_casting",
        points=(Point(1589, 935, Reference.RIGHT),
                Point(1511, 932, Reference.RIGHT)),  # Moved by Flash Heal
        controller_offset=True,
        threshold=0.75),
    Template(
        name="mercy_flash_heal",
        points=(Point(1581, 934, Reference.RIGHT),),
        controller_offset=True),
    Template(
        name="mercy_heal_beam",
        points=(Point(807, 672, Reference.CENTER),),
        threshold=0.8),
    Template(
        name="mercy_damage_beam",
        points=(Point(1080, 673, Reference.CENTER),),
        threshold=0.7),
    Template(
        name="kiriko_suzu",
        points=(Point(1378, 926, Reference.RIGHT),),
        threshold=0.8),
    Template(
        name="kiriko_swift_step",
        points=(Point(1308, 922, Reference.RIGHT),),
        threshold=0.8),
    Template(
        name="juno_glide_boost",
        points=(Point(1425, 929, Reference.RIGHT),),
        threshold=0.85),
    Template(
        name="juno_pulsar_torpedoes",
        points=(Point(1581, 940, Reference.RIGHT),)),
    Template(
        name="juno_pulsar_torpedoes_fire",
        points=(Point(1579, 936, Reference.LEFT),),
        threshold=0.8),
    Template(
        name="lucio_heal",
        points=(Point(796, 668, Reference.CENTER),)),
    Template(
        name="lucio_speed",
        points=(Point(1093, 668, Reference.CENTER),)),
    Template(
        name="zenyatta_harmony",
        points=(Point(738, 954, Reference.CENTER),),
        threshold=0.8),
    Template(
        name="zenyatta_discord",
        points=(Point(1157, 954, Reference.CENTER),),
        threshold=0.8),
    Template(
        name="mercy_staff",
        points=(Point(1768, 958, Reference.RIGHT),)),
    Template(
        name="mercy_pistol",
        points=(Point(1669, 946, Reference.RIGHT),)),
    Template(
        name="mercy_pistol_ult",
        points=(Point(1669, 945, Reference.RIGHT),)),
    Template(
        name="juno_weapon",
        points=(Point(1679, 950, Reference.RIGHT),)),
    Template(
        name="kiriko_weapon",
        points=(Point(1682, 964, Reference.RIGHT),)),
    Template(
        name="lucio_weapon",
        points=(Point(1702, 958, Reference.RIGHT),)),
    Template(
        name="zenyatta_weapon",
        points=(Point(1717, 966, Reference.RIGHT),)),
    Template(
        name="brigitte_weapon",
        points=(Point(1697, 958, Reference.RIGHT),)),
    Template(
        name="baptiste_weapon",
        points=(Point(1722, 963, Reference.RIGHT),)),
]


# Add templates for Mercy's beam target
for hero in HEROES:
    TEMPLATES.append(Template(
        name=f"mercy_beams_{normalize_hero_name(hero)}",
        points=(Point(926, 655, Reference.CENTER),),
        threshold=0.8,
        low_priority=True))


# Add templates for Mercy's resurrect target
for hero in HEROES:
    TEMPLATES.append(Template(
        name=f"mercy_resurrects_{normalize_hero_name(hero)}",
        points=(Point(918, 302, Reference.CENTER),),
        threshold=0.8,
        window_secs=10.0))


TRIGGERS: list[Trigger] = [
    Trigger(
        name="Resurrect Casting",
        setting="RESURRECT_CASTING",
        hero=Hero.MERCY,
        templates=("mercy_resurrects_<hero>",
                   "mercy_resurrect_casting"),
        conditional=True,
        expiry_secs=0.0,
        default_response=Response(
            type=ResponseType.CONSTANT,
            intensity=0.67,
            disconnect_buffer_secs=0.2)),
    Trigger(
        name="Resurrect",
        setting="RESURRECT",
        hero=Hero.MERCY,
        templates=("mercy_resurrects_<hero>",
                   "save",
                   "mercy_resurrect_cd"),
        conditional=False,
        expiry_secs=5.0,
        default_response=Response(
            type=ResponseType.CONSTANT,
            intensity=1.0,
            duration=8.0)),
    Trigger(
        name="Flash Heal",
        setting="FLASH_HEAL",
        hero=Hero.MERCY,
        templates=("mercy_beams_<hero>",
                   "mercy_flash_heal",),
        conditional=False,
        expiry_secs=5.0,
        default_response=Response(
            type=ResponseType.CONSTANT,
            intensity=1.0,
            duration=0.5)),
    Trigger(
        name="Healing Beam",
        setting="HEAL_BEAM",
        hero=Hero.MERCY,
        templates=("mercy_beams_<hero>",
                   "mercy_heal_beam",),
        conditional=True,
        expiry_secs=0.0,
        default_response=Response(
            type=ResponseType.CONSTANT,
            intensity=0.15,
            disconnect_buffer_secs=0.3)),
    Trigger(
        name="Damage Beam",
        setting="DAMAGE_BEAM",
        hero=Hero.MERCY,
        templates=("mercy_beams_<hero>",
                   "mercy_damage_beam",),
        conditional=True,
        expiry_secs=0.0,
        default_response=Response(
            type=ResponseType.CONSTANT,
            intensity=0.2,
            disconnect_buffer_secs=0.3)),
    Trigger(
        name="Protection Suzu",
        setting="PROTECTION_SUZU",
        hero=Hero.KIRIKO,
        templates=("kiriko_suzu",),
        conditional=False,
        expiry_secs=5.0,
        default_response=Response(
            type=ResponseType.CONSTANT,
            intensity=0.7,
            duration=4.0)),
    Trigger(
        name="Swift Step",
        setting="SWIFT_STEP",
        hero=Hero.KIRIKO,
        templates=("kiriko_swift_step",),
        conditional=False,
        expiry_secs=5.0,
        default_response=Response(
            type=ResponseType.CONSTANT,
            intensity=1.0,
            duration=0.5)),
    Trigger(
        name="Glide Boost",
        setting="GLIDE_BOOST",
        hero=Hero.JUNO,
        templates=("juno_glide_boost",),
        conditional=True,
        expiry_secs=0.0,
        default_response=Response(
            type=ResponseType.PATTERN,
            duration=4.0,
            pattern=Pattern(
                [Vibration(0.10, 0.8), Vibration(0.15, 0.8), Vibration(0.20, 0.8), Vibration(0.25, 10.0)]),
            disconnect_buffer_secs=0.3)),
    Trigger(
        name="Pulsar Torpedoes Lock",
        setting="PULSAR_TORPEDOES_LOCK",
        hero=Hero.JUNO,
        templates=("juno_pulsar_torpedoes",),
        conditional=True,
        expiry_secs=0.0,
        default_response=Response(
            type=ResponseType.PATTERN,
            pattern=Pattern([Vibration(0.15, 0.5), Vibration(0.20, 0.5), Vibration(0.25, 0.5), Vibration(0.30, 0.5),
                             Vibration(0.35, 0.5), Vibration(0.40, 0.5), Vibration(0.45, 0.5),
                             Vibration(0.50, 10.0)]),
            disconnect_buffer_secs=0.3)),
    Trigger(
        name="Pulsar Torpedoes Fire",
        setting="PULSAR_TORPEDOES_FIRE",
        hero=Hero.JUNO,
        templates=("juno_pulsar_torpedoes_fire",),
        conditional=False,
        expiry_secs=5.0,
        default_response=Response(
            type=ResponseType.CONSTANT,
            intensity=1.0,
            duration=1.3)),
    Trigger(
        name="Healing Boost",
        setting="HEALING_SONG",
        hero=Hero.LUCIO,
        templates=("lucio_heal",),
        conditional=True,
        expiry_secs=0.0,
        default_response=Response(
            type=ResponseType.CONSTANT,
            intensity=0.15,
            disconnect_buffer_secs=0.2)),
    Trigger(
        name="Speed Boost",
        setting="SPEED_SONG",
        hero=Hero.LUCIO,
        templates=("lucio_speed",),
        conditional=True,
        expiry_secs=0.0,
        default_response=Response(
            type=ResponseType.CONSTANT,
            intensity=0.3,
            disconnect_buffer_secs=0.2)),
    Trigger(
        name="Orb of Harmony",
        setting="HARMONY_ORB",
        hero=Hero.ZENYATTA,
        templates=("zenyatta_harmony",),
        conditional=True,
        expiry_secs=0.0,
        default_response=Response(
            type=ResponseType.CONSTANT,
            intensity=0.15,
            disconnect_buffer_secs=0.9)),
    Trigger(
        name="Orb of Discord",
        setting="DISCORD_ORB",
        hero=Hero.ZENYATTA,
        templates=("zenyatta_discord",),
        conditional=True,
        expiry_secs=0.0,
        default_response=Response(
            type=ResponseType.CONSTANT,
            intensity=0.2,
            disconnect_buffer_secs=0.9)),
    Trigger(
        name="Elimination",
        setting="ELIMINATION",
        hero=None,
        templates=("elimination",),
        conditional=False,
        expiry_secs=2.8,
        default_response=Response(
            type=ResponseType.CONSTANT,
            intensity=0.3,
            duration=6.0)),
    Trigger(
        name="Assist",
        setting="ASSIST",
        hero=None,
        templates=("assist",),
        conditional=False,
        expiry_secs=2.8,
        default_response=Response(
            type=ResponseType.CONSTANT,
            intensity=0.2,
            duration=3.0)),
    Trigger(
        name="Save",
        setting="SAVE",
        hero=None,
        templates=("save",),
        conditional=False,
        expiry_secs=2.8,
        default_response=Response(
            type=ResponseType.CONSTANT,
            intensity=0.8,
            duration=6.0)),
    Trigger(
        name="Hacked by Sombra",
        setting="HACKED_BY_SOMBRA",
        hero=None,
        templates=("hacked",),
        conditional=True,
        expiry_secs=0.0,
        default_response=Response(
            type=ResponseType.SILENCE,
            pattern=Pattern([Vibration(1.0, 0.5), Vibration(0.3, 0.5), Vibration(0.6, 0.5), Vibration(0.3, 0.25),
                             Vibration(1.0, 0.75), Vibration(0.0, 0.25), Vibration(1.0, 0.5), Vibration(0.0, 0.25),
                             Vibration(0.6, 0.5), Vibration(0.3, 0.5), Vibration(1.0, 0.5)]),
            disconnect_buffer_secs=0.5)),
    Trigger(
        name="Beamed by Mercy",
        setting="BEAMED_BY_MERCY",
        hero=None,
        templates=("being_beamed",),
        conditional=True,
        expiry_secs=0.0,
        default_response=Response(
            type=ResponseType.CONSTANT,
            intensity=0.3)),
    Trigger(
        name="Orbed by Zenyatta",
        setting="ORBED_BY_ZENYATTA",
        hero=None,
        templates=("being_orbed",),
        conditional=True,
        expiry_secs=0.0,
        default_response=Response(
            type=ResponseType.CONSTANT,
            intensity=0.3)),
    Trigger(
        name="Ultimate",
        setting="ULTIMATE",
        hero=None,
        templates=("ultimate",),
        conditional=True,
        expiry_secs=0.0,
        default_response=Response(
            type=ResponseType.CONSTANT,
            intensity=0.05,
            disconnect_buffer_secs=0.5)),
    Trigger(
        name="Overtime",
        setting="OVERTIME",
        hero=None,
        templates=("overtime",),
        conditional=True,
        expiry_secs=0.0,
        default_response=Response(
            type=ResponseType.PATTERN,
            pattern=Pattern([Vibration(0.4, 0.1), Vibration(0.2, 0.4)]),
            disconnect_buffer_secs=2.0)),
    # Trigger(
    #     name="Victory",
    #     setting="VICTORY",
    #     hero=None,
    #     templates=("victory",),
    #     conditional=False,
    #     expiry_secs=10.0,
    #     default_response=Response(
    #         type=ResponseType.PATTERN,
    #         pattern=Pattern([Vibration(1.0, 0.5), Vibration(0.5, 0.5)]),
    #         pattern_loop=8)),
    # Trigger(
    #     name="Defeat",
    #     setting="DEFEAT",
    #     hero=None,
    #     templates=("defeat",),
    #     conditional=False,
    #     expiry_secs=10.0,
    #     default_response=Response(
    #         type=ResponseType.PATTERN,
    #         pattern=Pattern([Vibration(0.5, 0.5), Vibration(0.2, 0.5)]),
    #         pattern_loop=6)),
    Trigger(
        name="Endorsement Received",
        setting="ENDORSEMENT_RECEIVED",
        hero=None,
        templates=("endorsement",),
        conditional=False,
        expiry_secs=4.83,
        default_response=Response(
            type=ResponseType.PATTERN,
            pattern=Pattern([Vibration(1.0, 0.1), Vibration(0.0, 0.1), Vibration(1.0, 0.1), Vibration(0.0, 0.1),
                             Vibration(1.0, 3.5)]))),
    Trigger(
        name="Kill Cam",
        setting="KILLCAM",
        hero=None,
        templates=("killcam",),
        conditional=True,
        expiry_secs=0.0,
        default_response=Response(
            type=ResponseType.SILENCE,
            disconnect_buffer_secs=0.5)),
    Trigger(
        name="Spectating",
        setting="SPECTATING",
        hero=None,
        templates=("death_spec",),
        conditional=True,
        expiry_secs=0.0,
        default_response=Response(
            type=ResponseType.SILENCE,
            disconnect_buffer_secs=0.5)),
]


TEMPLATES_DICT: dict[str, Template] = {
    template.name: template for template in TEMPLATES}
TRIGGERS_DICT: dict[str, Trigger] = {
    trigger.name: trigger for trigger in TRIGGERS}
TRIGGERS_HERO_DICT: dict[Hero, list[Trigger]] = {
    hero: [trigger for trigger in TRIGGERS if trigger.hero is None or trigger.hero is hero]
    for hero in Hero}
