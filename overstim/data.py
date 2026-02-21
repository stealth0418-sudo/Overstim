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

from .model import ReferenceX, ReferenceY, Point, Template, ResponseType, Vibration, Pattern, Response, Hero, Trigger


HEROES: dict[str, str] = {
    "Ana": "ana",
    "Ashe": "ashe",
    "Babtiste": "babtiste",
    "Bastion": "bastion",
    "Brigitte": "brigitte",
    "Cassidy": "cassidy",
    "Doomfist": "doomfist",
    "D.Va": "dva",
    "Echo": "echo",
    "Freja": "freja",
    "Genji": "genji",
    "Hanzo": "hanzo",
    "Hazard": "hazard",
    "Illari": "illari",
    "Junker Queen": "junker_queen",
    "Junkrat": "junkrat",
    "Juno": "juno",
    "Kiriko": "kiriko",
    "Lifeweaver": "lifeweaver",
    "Lúcio": "lucio",
    "Mauga": "mauga",
    "Mei": "mei",
    "Mercy": "mercy",
    "Moira": "moira",
    "Orisa": "orisa",
    "Pharah": "pharah",
    "Ramattra": "ramattra",
    "Reaper": "reaper",
    "Reinhardt": "reinhardt",
    "Roadhog": "roadhog",
    "Sigma": "sigma",
    "Sojourn": "sojourn",
    "Soldier: 76": "soldier_76",
    "Sombra": "sombra",
    "Symmetra": "symmetra",
    "Torbjörn": "torbjorn",
    "Tracer": "tracer",
    "Venture": "venture",
    "Widowmaker": "widowmaker",
    "Winston": "winston",
    "Wrecking Ball": "wrecking_ball",
    "Wuyang": "wuyang",
    "Zarya": "zarya",
    "Zenyatta": "zenyatta",
}


TEMPLATES: list[Template] = [
    Template(
        name="elimination",
        points=(Point(833, 751, ReferenceX.CENTER, ReferenceY.TOP),
                Point(833, 786, ReferenceX.CENTER, ReferenceY.TOP),
                Point(833, 821, ReferenceX.CENTER, ReferenceY.TOP)),
        add_size_px=(100, 0),
        detect_multiple=True,
        threshold=0.87,
        enemy_ui_color_inverted=True),
    Template(
        name="assist",
        points=(Point(833, 751, ReferenceX.CENTER, ReferenceY.TOP),
                Point(833, 786, ReferenceX.CENTER, ReferenceY.TOP),
                Point(833, 821, ReferenceX.CENTER, ReferenceY.TOP)),
        add_size_px=(100, 0),
        detect_multiple=True,
        threshold=0.87,
        enemy_ui_color_inverted=True),
    Template(
        name="save",
        points=(Point(729, 751, ReferenceX.CENTER, ReferenceY.TOP),
                Point(729, 786, ReferenceX.CENTER, ReferenceY.TOP),
                Point(729, 821, ReferenceX.CENTER, ReferenceY.TOP)),
        add_size_px=(130, 0),
        detect_multiple=True,
        threshold=0.8,
        friendly_ui_color_inverted=True),
    Template(
        name="saved_teammate",
        points=(Point(729, 758, ReferenceX.CENTER, ReferenceY.TOP),
                Point(729, 793, ReferenceX.CENTER, ReferenceY.TOP),
                Point(729, 828, ReferenceX.CENTER, ReferenceY.TOP)),
        add_size_px=(230, 0),
        detect_multiple=True,
        threshold=0.8,
        friendly_ui_color_inverted=True,
        teammate=True),
    Template(
        name="hacked",
        points=(Point(171, 862, ReferenceX.LEFT, ReferenceY.BOTTOM),),
        low_priority=True),
    Template(
        name="being_beamed",
        points=(Point(461, 763, ReferenceX.LEFT, ReferenceY.BOTTOM),)),
    Template(
        name="being_orbed",
        points=(Point(465, 760, ReferenceX.LEFT, ReferenceY.BOTTOM),),
        add_size_px=(120, 0)),
    # Template(
    #     name="ultimate",
    #     points=(Point(950, 912, Reference.CENTER, ReferenceY.BOTTOM),),
    #     threshold=0.75,
    #     low_priority=True),
    Template(
        name="endorsement",
        points=(Point(67, 942, ReferenceX.LEFT, ReferenceY.BOTTOM),   # Main menu
                Point(67, 896, ReferenceX.LEFT, ReferenceY.BOTTOM),   # Main menu, open chat
                Point(67, 622, ReferenceX.LEFT, ReferenceY.BOTTOM),   # POTG
                Point(67, 576, ReferenceX.LEFT, ReferenceY.BOTTOM)),  # POTG, open chat
        low_priority=True),
    Template(
        name="overtime",
        points=(Point(903, 39, ReferenceX.CENTER, ReferenceY.TOP),),
        add_size_px=(23, 0),
        threshold=0.6,
        low_priority=True),
    Template(
        name="killcam",
        points=(Point(899, 981, ReferenceX.CENTER, ReferenceY.BOTTOM),),
        threshold=0.8,
        low_priority=True),
    Template(
        name="death_spec",
        points=(Point(1466, 60, ReferenceX.RIGHT, ReferenceY.TOP),),
        threshold=0.8,
        low_priority=True),
    Template(
        name="mercy_resurrect_cd",
        points=(Point(1573, 931, ReferenceX.RIGHT, ReferenceY.BOTTOM),
                Point(1495, 928, ReferenceX.RIGHT, ReferenceY.BOTTOM),),  # Moved by Flash Heal
        controller_offset=True,
        threshold=0.79),
    Template(
        name="mercy_resurrect_casting",
        points=(Point(1581, 935, ReferenceX.RIGHT, ReferenceY.BOTTOM),
                Point(1503, 932, ReferenceX.RIGHT, ReferenceY.BOTTOM)),  # Moved by Flash Heal
        controller_offset=True,
        threshold=0.75),
    Template(
        name="mercy_flash_heal",
        points=(Point(1573, 934, ReferenceX.RIGHT, ReferenceY.BOTTOM),),
        controller_offset=True),
    Template(
        name="mercy_heal_beam",
        points=(Point(807, 672, ReferenceX.CENTER, ReferenceY.CENTER),),
        threshold=0.8),
    Template(
        name="mercy_damage_beam",
        points=(Point(1080, 673, ReferenceX.CENTER, ReferenceY.CENTER),),
        threshold=0.7),
    Template(
        name=f"mercy_beams_teammate",
        points=(Point(926, 655, ReferenceX.CENTER, ReferenceY.CENTER),),
        threshold=0.8,
        low_priority=True,
        teammate=True),
    Template(
        name="kiriko_suzu",
        points=(Point(1367, 926, ReferenceX.RIGHT, ReferenceY.BOTTOM),),
        threshold=0.8),
    Template(
        name="kiriko_swift_step",
        points=(Point(1297, 922, ReferenceX.RIGHT, ReferenceY.BOTTOM),),
        threshold=0.8),
    Template(
        name="juno_glide_boost",
        points=(Point(1420, 929, ReferenceX.RIGHT, ReferenceY.BOTTOM),),
        threshold=0.85),
    Template(
        name="juno_pulsar_torpedoes",
        points=(Point(1576, 940, ReferenceX.RIGHT, ReferenceY.BOTTOM),)),
    Template(
        name="juno_pulsar_torpedoes_fire",
        points=(Point(1574, 936, ReferenceX.LEFT, ReferenceY.BOTTOM),),
        threshold=0.8),
    Template(
        name="lucio_heal",
        points=(Point(796, 668, ReferenceX.CENTER, ReferenceY.CENTER),)),
    Template(
        name="lucio_speed",
        points=(Point(1093, 668, ReferenceX.CENTER, ReferenceY.CENTER),)),
    Template(
        name="zenyatta_harmony",
        points=(Point(738, 954, ReferenceX.CENTER, ReferenceY.BOTTOM),),
        threshold=0.8),
    Template(
        name="zenyatta_discord",
        points=(Point(1157, 954, ReferenceX.CENTER, ReferenceY.BOTTOM),),
        threshold=0.8),
    Template(
        name="mercy_staff",
        points=(Point(1768, 958, ReferenceX.RIGHT, ReferenceY.BOTTOM),)),
    Template(
        name="mercy_pistol",
        points=(Point(1669, 946, ReferenceX.RIGHT, ReferenceY.BOTTOM),)),
    Template(
        name="mercy_pistol_ult",
        points=(Point(1669, 945, ReferenceX.RIGHT, ReferenceY.BOTTOM),)),
    Template(
        name="juno_weapon",
        points=(Point(1679, 950, ReferenceX.RIGHT, ReferenceY.BOTTOM),)),
    Template(
        name="kiriko_weapon",
        points=(Point(1682, 964, ReferenceX.RIGHT, ReferenceY.BOTTOM),)),
    Template(
        name="lucio_weapon",
        points=(Point(1702, 958, ReferenceX.RIGHT, ReferenceY.BOTTOM),)),
    Template(
        name="zenyatta_weapon",
        points=(Point(1717, 966, ReferenceX.RIGHT, ReferenceY.BOTTOM),)),
    Template(
        name="brigitte_weapon",
        points=(Point(1697, 958, ReferenceX.RIGHT, ReferenceY.BOTTOM),)),
    Template(
        name="baptiste_weapon",
        points=(Point(1722, 963, ReferenceX.RIGHT, ReferenceY.BOTTOM),)),
]


TRIGGERS: list[Trigger] = [
    Trigger(
        name="Resurrect Casting",
        setting="RESURRECT_CASTING",
        hero=Hero.MERCY,
        templates=("mercy_resurrect_casting",),
        conditional=True,
        expiry_secs=0.0,
        default_enabled=True,
        default_response=Response(
            type=ResponseType.CONSTANT,
            intensity=0.67,
            disconnect_buffer_secs=0.2)),
    Trigger(
        name="Resurrect",
        setting="RESURRECT",
        hero=Hero.MERCY,
        templates=("save",
                   "saved_teammate",
                   "mercy_resurrect_cd"),
        conditional=False,
        expiry_secs=5.0,
        default_enabled=True,
        default_response=Response(
            type=ResponseType.CONSTANT,
            intensity=1.0,
            duration=8.0)),
    Trigger(
        name="Flash Heal",
        setting="FLASH_HEAL",
        hero=Hero.MERCY,
        templates=("mercy_beams_teammate",
                   "mercy_flash_heal",),
        conditional=False,
        expiry_secs=5.0,
        default_enabled=True,
        default_response=Response(
            type=ResponseType.CONSTANT,
            intensity=1.0,
            duration=0.5)),
    Trigger(
        name="Healing Beam",
        setting="HEAL_BEAM",
        hero=Hero.MERCY,
        templates=("mercy_beams_teammate",
                   "mercy_heal_beam",),
        conditional=True,
        expiry_secs=0.0,
        default_enabled=True,
        default_response=Response(
            type=ResponseType.CONSTANT,
            intensity=0.15,
            disconnect_buffer_secs=0.3)),
    Trigger(
        name="Damage Beam",
        setting="DAMAGE_BEAM",
        hero=Hero.MERCY,
        templates=("mercy_beams_teammate",
                   "mercy_damage_beam",),
        conditional=True,
        expiry_secs=0.0,
        default_enabled=True,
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
        default_enabled=True,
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
        default_enabled=True,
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
        default_enabled=True,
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
        default_enabled=True,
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
        default_enabled=True,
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
        default_enabled=True,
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
        default_enabled=True,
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
        default_enabled=True,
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
        default_enabled=True,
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
        default_enabled=True,
        default_response=Response(
            type=ResponseType.CONSTANT,
            intensity=0.3,
            duration=6.0)),
    Trigger(
        name="Assist",
        setting="ASSIST",
        hero=None,
        templates=("mercy_beams_teammate",
                   "assist",),
        conditional=False,
        expiry_secs=2.8,
        default_enabled=True,
        default_response=Response(
            type=ResponseType.CONSTANT,
            intensity=0.2,
            duration=3.0)),
    Trigger(
        name="Save",
        setting="SAVE",
        hero=None,
        templates=("save",
                   "saved_teammate"),
        conditional=False,
        expiry_secs=2.8,
        default_enabled=True,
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
        default_enabled=True,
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
        default_enabled=False,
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
        default_enabled=False,
        default_response=Response(
            type=ResponseType.CONSTANT,
            intensity=0.3)),
    # Trigger(
    #     name="Ultimate",
    #     setting="ULTIMATE",
    #     hero=None,
    #     templates=("ultimate",),
    #     conditional=True,
    #     expiry_secs=0.0,
    #     default_response=Response(
    #         type=ResponseType.CONSTANT,
    #         intensity=0.05,
    #         disconnect_buffer_secs=0.5)),
    Trigger(
        name="Overtime",
        setting="OVERTIME",
        hero=None,
        templates=("overtime",),
        conditional=True,
        expiry_secs=0.0,
        default_enabled=False,
        default_response=Response(
            type=ResponseType.PATTERN,
            pattern=Pattern([Vibration(0.4, 0.1), Vibration(0.2, 0.4)]),
            disconnect_buffer_secs=2.0)),
    Trigger(
        name="Endorsement Received",
        setting="ENDORSEMENT_RECEIVED",
        hero=None,
        templates=("endorsement",),
        conditional=False,
        expiry_secs=4.83,
        default_enabled=True,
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
        default_enabled=True,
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
        default_enabled=True,
        default_response=Response(
            type=ResponseType.SILENCE,
            disconnect_buffer_secs=0.5)),
]


TRIGGER_START = Trigger(
    name="Start",
    setting="START",
    hero=None,
    templates=(),
    conditional=False,
    expiry_secs=0.0,
    default_enabled=True,
    default_response=Response(
        type=ResponseType.PATTERN,
        pattern=Pattern([Vibration(0.5, 0.1), Vibration(0.0, 0.15), Vibration(0.5, 0.1)])))


TEMPLATES_DICT: dict[str, Template] = {
    template.name: template for template in TEMPLATES}
TRIGGERS_DICT: dict[str, Trigger] = {
    trigger.name: trigger for trigger in TRIGGERS}
TRIGGERS_HERO_DICT: dict[Hero, list[Trigger]] = {
    hero: [trigger for trigger in TRIGGERS if trigger.hero is None or trigger.hero is hero]
    for hero in Hero}
