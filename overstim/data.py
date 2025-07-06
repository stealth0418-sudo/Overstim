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

from .model import Template, ResponseType, Vibration, Pattern, Response, Hero, Trigger


TEMPLATES = [
    Template(
        name="elimination",
        points_px=((833, 751), (833, 786), (833, 821)),
        add_size_px=(100, 0),
        detect_multiple=True,
        threshold=0.87),
    Template(
        name="assist",
        points_px=((833, 751), (833, 786), (833, 821)),
        add_size_px=(100, 0),
        detect_multiple=True,
        threshold=0.87),
    Template(
        name="save",
        points_px=((729, 751), (729, 786), (729, 821)),
        add_size_px=(125, 0),
        detect_multiple=True,
        threshold=0.8),
    Template(
        name="hacked",
        points_px=((172, 860),)),
    Template(
        name="being_beamed",
        points_px=((461, 763),)),
    Template(
        name="being_orbed",
        points_px=((465, 760),),
        add_size_px=(120, 0)),
    Template(
        name="endorsement",
        points_px=((73, 936), (73, 890), (73, 641), (73, 595))),
    Template(
        name="overtime",
        points_px=((906, 39),),
        add_size_px=(17, 0),
        threshold=0.6),
    Template(
        name="victory",
        points_px=((1065, 458),),
        threshold=0.75),
    Template(
        name="defeat",
        points_px=((953, 459),),
        threshold=0.75),
    Template(
        name="killcam",
        points_px=((874, 983),),
        threshold=0.8),
    Template(
        name="death_spec",
        points_px=((1466, 63),),
        threshold=0.8),
    Template(
        name="mercy_resurrect_cd",
        # With controller, Flash Heal, both
        points_px=((1581, 931), (1563, 930), (1503, 928), (1485, 927),),
        threshold=0.89,
        depends_on_template="save"),
    Template(
        name="mercy_resurrect_casting",
        points_px=((1589, 935),),
        threshold=0.8),
    Template(
        name="mercy_flash_heal",
        # With controller
        points_px=((1581, 934), (1563, 930),)),
    Template(
        name="mercy_heal_beam",
        points_px=((807, 672),),
        threshold=0.8),
    Template(
        name="mercy_damage_beam",
        points_px=((1080, 673),),
        threshold=0.7),
    Template(
        name="kiriko_suzu",
        points_px=((1378, 926),),
        depends_on_template="save"),
    Template(
        name="kiriko_swift_step",
        points_px=((1308, 922),)),
    Template(
        name="juno_glide_boost",
        points_px=((1425, 929),),
        threshold=0.85),
    Template(
        name="juno_pulsar_torpedoes",
        points_px=((1581, 940),)),
    Template(
        name="juno_pulsar_torpedoes_fire",
        # Left and right muzzle flash
        points_px=((464, 346), (1456, 346)),
        threshold=0.98,
        color_check=1.0),
    Template(
        name="lucio_heal",
        points_px=((796, 668),)),
    Template(
        name="lucio_speed",
        points_px=((1093, 668),)),
    Template(
        name="zenyatta_harmony",
        points_px=((738, 954),)),
    Template(
        name="zenyatta_discord",
        points_px=((1157, 954),)),
    Template(
        name="mercy_staff",
        points_px=((1768, 958),)),
    Template(
        name="mercy_pistol",
        points_px=((1669, 946),)),
    Template(
        name="mercy_pistol_ult",
        points_px=((1669, 945),)),
    Template(
        name="juno_weapon",
        points_px=((1679, 950),)),
    Template(
        name="kiriko_weapon",
        points_px=((1682, 964),)),
    Template(
        name="lucio_weapon",
        points_px=((1702, 958),)),
    Template(
        name="zenyatta_weapon",
        points_px=((1717, 966),)),
    Template(
        name="brigitte_weapon",
        points_px=((1697, 958),)),
    Template(
        name="baptiste_weapon",
        points_px=((1722, 963),)),
]


TRIGGERS = [
    Trigger(
        name="Resurrect Casting",
        setting="RESURRECT_CASTING",
        hero=Hero.MERCY,
        template="mercy_resurrect_casting",
        conditional=True,
        low_priority=False,
        default_response=Response(
            type=ResponseType.CONSTANT,
            intensity=0.67,
            disconnect_buffer_secs=0.2)),
    Trigger(
        name="Resurrect",
        setting="RESURRECT",
        hero=Hero.MERCY,
        template="mercy_resurrect_cd",
        conditional=False,
        low_priority=False,
        default_response=Response(
            type=ResponseType.CONSTANT,
            intensity=1.0,
            duration=8.0)),
    Trigger(
        name="Flash Heal",
        setting="FLASH_HEAL",
        hero=Hero.MERCY,
        template="mercy_flash_heal",
        conditional=False,
        low_priority=False,
        default_response=Response(
            type=ResponseType.CONSTANT,
            intensity=1.0,
            duration=0.5)),
    Trigger(
        name="Healing Beam",
        setting="HEAL_BEAM",
        hero=Hero.MERCY,
        template="mercy_heal_beam",
        conditional=True,
        low_priority=False,
        default_response=Response(
            type=ResponseType.CONSTANT,
            intensity=0.15,
            disconnect_buffer_secs=0.3)),
    Trigger(
        name="Damage Beam",
        setting="DAMAGE_BEAM",
        hero=Hero.MERCY,
        template="mercy_damage_beam",
        conditional=True,
        low_priority=False,
        default_response=Response(
            type=ResponseType.CONSTANT,
            intensity=0.2,
            disconnect_buffer_secs=0.3)),
    Trigger(
        name="Suzu with Save",
        setting="SUZU_WITH_SAVE",
        hero=Hero.KIRIKO,
        template="kiriko_suzu",
        conditional=False,
        low_priority=False,
        default_response=Response(
            type=ResponseType.CONSTANT,
            intensity=1.0,
            duration=8.0)),
    Trigger(
        name="Swift Step",
        setting="SWIFT_STEP",
        hero=Hero.KIRIKO,
        template="kiriko_swift_step",
        conditional=False,
        low_priority=False,
        default_response=Response(
            type=ResponseType.CONSTANT,
            intensity=1.0,
            duration=0.5)),
    Trigger(
        name="Glide Boost",
        setting="GLIDE_BOOST",
        hero=Hero.JUNO,
        template="juno_glide_boost",
        conditional=True,
        low_priority=False,
        default_response=Response(
            type=ResponseType.PATTERN,
            duration=4.0,
            pattern=Pattern(
                [Vibration(0.10, 0.8), Vibration(0.15, 0.8), Vibration(0.20, 0.8), Vibration(0.25, 10.0)]))),
    Trigger(
        name="Pulsar Torpedoes Lock",
        setting="PULSAR_TORPEDOES_LOCK",
        hero=Hero.JUNO,
        template="juno_pulsar_torpedoes",
        conditional=True,
        low_priority=False,
        default_response=Response(
            type=ResponseType.PATTERN,
            pattern=Pattern([Vibration(0.15, 0.5), Vibration(0.20, 0.5), Vibration(0.25, 0.5), Vibration(0.30, 0.5),
                             Vibration(0.35, 0.5), Vibration(0.40, 0.5), Vibration(0.45, 0.5),
                             Vibration(0.50, 10.0)]),
            disconnect_buffer_secs=0.37)),
    Trigger(
        name="Pulsar Torpedoes Fire",
        setting="PULSAR_TORPEDOES_FIRE",
        hero=Hero.JUNO,
        template="juno_pulsar_torpedoes_fire",
        conditional=False,
        low_priority=False,
        default_response=Response(
            type=ResponseType.CONSTANT,
            intensity=1.0,
            duration=1.3)),
    Trigger(
        name="Healing Song",
        setting="HEALING_SONG",
        hero=Hero.LUCIO,
        template="lucio_heal",
        conditional=True,
        low_priority=False,
        default_response=Response(
            type=ResponseType.CONSTANT,
            intensity=0.15,
            disconnect_buffer_secs=0.2)),
    Trigger(
        name="Speed Song",
        setting="SPEED_SONG",
        hero=Hero.LUCIO,
        template="lucio_speed",
        conditional=True,
        low_priority=False,
        default_response=Response(
            type=ResponseType.CONSTANT,
            intensity=0.3,
            disconnect_buffer_secs=0.2)),
    Trigger(
        name="Harmony Orb",
        setting="HARMONY_ORB",
        hero=Hero.ZENYATTA,
        template="zenyatta_harmony",
        conditional=True,
        low_priority=False,
        default_response=Response(
            type=ResponseType.CONSTANT,
            intensity=0.15,
            disconnect_buffer_secs=0.9)),
    Trigger(
        name="Discord Orb",
        setting="DISCORD_ORB",
        hero=Hero.ZENYATTA,
        template="zenyatta_discord",
        conditional=True,
        low_priority=False,
        default_response=Response(
            type=ResponseType.CONSTANT,
            intensity=0.2,
            disconnect_buffer_secs=0.9)),
    Trigger(
        name="Elimination",
        setting="ELIMINATION",
        hero=None,
        template="elimination",
        conditional=False,
        low_priority=False,
        default_response=Response(
            type=ResponseType.CONSTANT,
            intensity=0.3,
            duration=6.0)),
    Trigger(
        name="Assist",
        setting="ASSIST",
        hero=None,
        template="assist",
        conditional=False,
        low_priority=False,
        default_response=Response(
            type=ResponseType.CONSTANT,
            intensity=0.2,
            duration=3.0)),
    Trigger(
        name="Save",
        setting="SAVE",
        hero=None,
        template="save",
        conditional=False,
        low_priority=False,
        default_response=Response(
            type=ResponseType.CONSTANT,
            intensity=0.5,
            duration=4.0)),
    Trigger(
        name="Hacked by Sombra",
        setting="HACKED_BY_SOMBRA",
        hero=None,
        template="hacked",
        conditional=True,
        low_priority=True,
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
        template="being_beamed",
        conditional=True,
        low_priority=False,
        default_response=Response(
            type=ResponseType.CONSTANT,
            intensity=0.3)),
    Trigger(
        name="Orbed by Zenyatta",
        setting="ORBED_BY_ZENYATTA",
        hero=None,
        template="being_orbed",
        conditional=True,
        low_priority=False,
        default_response=Response(
            type=ResponseType.CONSTANT,
            intensity=0.3)),
    Trigger(
        name="Overtime",
        setting="OVERTIME",
        hero=None,
        template="overtime",
        conditional=True,
        low_priority=True,
        default_response=Response(
            type=ResponseType.PATTERN,
            pattern=Pattern([Vibration(0.4, 0.1), Vibration(0.2, 0.4)]),
            disconnect_buffer_secs=1.0)),
    Trigger(
        name="Victory",
        setting="VICTORY",
        hero=None,
        template="victory",
        conditional=False,
        low_priority=True,
        default_response=Response(
            type=ResponseType.PATTERN,
            pattern=Pattern([Vibration(1.0, 0.5), Vibration(0.5, 0.5)]),
            pattern_loop=7)),
    Trigger(
        name="Defeat",
        setting="DEFEAT",
        hero=None,
        template="defeat",
        conditional=False,
        low_priority=True,
        default_response=Response(
            type=ResponseType.PATTERN,
            pattern=Pattern([Vibration(0.5, 0.5), Vibration(0.2, 0.5)]),
            pattern_loop=7)),
    Trigger(
        name="Endorsement Received",
        setting="ENDORSEMENT_RECEIVED",
        hero=None,
        template="endorsement",
        conditional=False,
        low_priority=True,
        default_response=Response(
            type=ResponseType.PATTERN,
            pattern=Pattern([Vibration(1.0, 0.1), Vibration(0.0, 0.1), Vibration(1.0, 0.1), Vibration(0.0, 0.1),
                             Vibration(1.0, 3.5)]))),
    Trigger(
        name="Kill Cam",
        setting="KILLCAM",
        hero=None,
        template="killcam",
        conditional=True,
        low_priority=True,
        default_response=Response(
            type=ResponseType.SILENCE,
            disconnect_buffer_secs=0.5)),
    Trigger(
        name="Spectating",
        setting="SPECTATING",
        hero=None,
        template="death_spec",
        conditional=True,
        low_priority=True,
        default_response=Response(
            type=ResponseType.SILENCE,
            disconnect_buffer_secs=0.5)),
]


TEMPLATES_DICT = {template.name: template for template in TEMPLATES}
TRIGGERS_DICT = {trigger.name: trigger for trigger in TRIGGERS}
TRIGGERS_HERO_DICT = {hero: [trigger for trigger in TRIGGERS if trigger.hero is None or trigger.hero is hero]
                      for hero in Hero}
