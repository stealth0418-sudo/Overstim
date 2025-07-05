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

from .model import Template, ResponseType, Vibration, Pattern, Response, Hero, Trigger2, Trigger


TEMPLATES: dict[str, Template] = {
    "elimination": Template(
        points_px=((833, 751), (833, 786), (833, 821)),
        add_size_px=(100, 0),
        detect_multiple=True,
        threshold=0.8),
    "assist": Template(
        points_px=((833, 751), (833, 786), (833, 821)),
        add_size_px=(100, 0),
        detect_multiple=True,
        threshold=0.8),
    "save": Template(
        points_px=((729, 751), (729, 786), (729, 821)),
        add_size_px=(125, 0),
        detect_multiple=True,
        threshold=0.8),
    "hacked": Template(
        points_px=((172, 860),)),
    "being_beamed": Template(
        points_px=((461, 763),)),
    "being_orbed": Template(
        points_px=((465, 760),),
        add_size_px=(120, 0)),
    "endorsement": Template(
        points_px=((73, 936), (73, 890), (73, 641), (73, 595))),
    "overtime": Template(
        points_px=((903, 37),)),
    "victory": Template(
        points_px=((1065, 458),),
        threshold=0.8),
    "defeat": Template(
        points_px=((953, 459),),
        threshold=0.8),
    "killcam": Template(
        points_px=((41, 89),)),
    "death_spec": Template(
        points_px=((1416, 66),)),
    "mercy_resurrect_cd": Template(
        # With controller, Flash Heal, both
        points_px=((1581, 931), (1563, 930), (1503, 928), (1485, 927),)),
    "mercy_flash_heal": Template(
        # With controller
        points_px=((1581, 934), (1563, 930),)),
    "mercy_heal_beam": Template(
        points_px=((807, 672),),
        threshold=0.8),
    "mercy_damage_beam": Template(
        points_px=((1080, 673),),
        threshold=0.7),
    "juno_glide_boost": Template(
        points_px=((1425, 929),),
        threshold=0.85),
    "juno_pulsar_torpedoes": Template(
        points_px=((1581, 940),)),
    "juno_pulsar_torpedoes_fire": Template(
        # Left and right muzzle flash
        points_px=((464, 346), (1456, 346)),
        threshold=0.98,
        color_check=1.0),
    "lucio_heal": Template(
        points_px=((796, 668),)),
    "lucio_speed": Template(
        points_px=((1093, 668),)),
    "zenyatta_harmony": Template(
        points_px=((738, 954),)),
    "zenyatta_discord": Template(
        points_px=((1157, 954),)),
    "mercy_staff": Template(
        points_px=((1768, 958),)),
    "mercy_pistol": Template(
        points_px=((1669, 946),)),
    "mercy_pistol_ult": Template(
        points_px=((1669, 945),)),
    "juno_weapon": Template(
        points_px=((1679, 950),)),
    "kiriko_weapon": Template(
        points_px=((1682, 964),)),
    "lucio_weapon": Template(
        points_px=((1702, 958),)),
    "zenyatta_weapon": Template(
        points_px=((1717, 966),)),
    "brigitte_weapon": Template(
        points_px=((1697, 958),)),
    "baptiste_weapon": Template(
        points_px=((1722, 963),)),
}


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
