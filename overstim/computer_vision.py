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

import logging
import os
from math import gcd
from typing import NamedTuple

import cv2 as cv
import dxcam_cpp
import numpy as np

resolutions_21_by_9 = (
    (2560, 1080),  # WFHD
    (3440, 1440),  # WQHD
    (3840, 1600),  # WQHD+
    (5120, 2160),  # WUHD
    (5760, 2400),  # 5K UW
    (7680, 3200),  # 7K UW
    (8640, 3600),  # 8K UW
    (10240, 4320),  # 10K UW
)


def resolution_to_aspect_ratio_string(horizontal_resolution: int, vertical_resolution: int) -> str:
    if (horizontal_resolution, vertical_resolution) in resolutions_21_by_9:
        return "21:9"
    greatest_common_divisor = gcd(horizontal_resolution, vertical_resolution)
    return f"{horizontal_resolution // greatest_common_divisor}:{vertical_resolution // greatest_common_divisor}"


class Coord(NamedTuple):
    top: int
    left: int
    add_height: int = 0
    add_width: int = 0
    offsets: list[tuple[int, int]] | None = None


class ComputerVision:
    COORDS: dict[str, Coord] = {
        "elimination": Coord(751, 833, 0, 100),  # Notif in first row
        "assist": Coord(751, 833, 0, 100),  # Notif in first row
        "save": Coord(751, 729, 0, 125),  # Notif in first row
        "killcam": Coord(89, 41, 6, 7),
        "death_spec": Coord(66, 1416, 1, 3),
        "being_beamed": Coord(763, 461),
        "being_orbed": Coord(760, 465, 0, 120),  # Can be pushed right by Mercy beam icon
        "hacked": Coord(858, 172),
        "overtime": Coord(37, 903, 1, 1),
        "baptiste_weapon": Coord(963, 1722),
        "brigitte_weapon": Coord(958, 1697),
        "kiriko_weapon": Coord(964, 1682),
        "lucio_weapon": Coord(958, 1702),
        "lucio_heal": Coord(668, 796),
        "lucio_speed": Coord(668, 1093),
        "mercy_staff": Coord(958, 1768),
        "mercy_pistol": Coord(946, 1669),
        "mercy_pistol_ult": Coord(945, 1669),  # Pistol icon changes during ult
        "mercy_heal_beam": Coord(672, 807),
        "mercy_damage_beam": Coord(673, 1080),
        "mercy_resurrect_cd": Coord(931, 1581, offsets=[
            (-1, -18),  # With controller
            (-3, -78),  # With Flash Heal perk
            (-4, -96),  # With Flash Heal perk and controller
        ]),
        "zenyatta_weapon": Coord(966, 1717),
        "zenyatta_harmony": Coord(954, 738),
        "zenyatta_discord": Coord(954, 1157),
        "juno_weapon": Coord(950, 1679),
        "juno_glide_boost": Coord(933, 1428),
        "juno_pulsar_torpedoes": Coord(940, 1581),
        "juno_pulsar_torpedoes_timer": Coord(613, 447),
    }
    MASK_NAMES: list[str] = [
    ]

    def __init__(self, template_path: str, print_detected_resolution: bool = True) -> None:
        self.base_resolution = {"width": 1920, "height": 1080}
        self.base_aspect_ratio = self.base_resolution["width"] / self.base_resolution["height"]
        self.screen = dxcam_cpp.create(max_buffer_len=1)

        # Detect the user's screen resolution
        detected_resolution = self.screen.grab().shape[:2]
        self.final_resolution = {"width": detected_resolution[1], "height": detected_resolution[0]}
        self.resolution_mismatch = self.final_resolution != self.base_resolution
        if print_detected_resolution:
            logging.info(
                f"Detected monitor resolution as {self.final_resolution["width"]}x{self.final_resolution["height"]}.")

        # Detect the user's aspect ratio
        self.final_aspect_ratio = self.final_resolution["width"] / self.final_resolution["height"]
        self.aspect_ratio_mismatch = self.final_aspect_ratio != self.base_aspect_ratio
        if self.aspect_ratio_mismatch:
            logging.info(
                f"Detected monitor aspect ratio as "
                f"{resolution_to_aspect_ratio_string(self.final_resolution["width"], self.final_resolution["height"])}.")
            logging.info(
                f"Please ensure that your in-game aspect ratio is set to "
                f"{resolution_to_aspect_ratio_string(self.base_resolution["width"], self.base_resolution["height"])}. "
                f"If it already is, disregard this message.")

            # Calculate how to crop the screenshots to compensate for the monitor's aspect ratio
            horizontal_padding = abs(round((self.final_resolution["width"] - self.base_resolution["width"]) // 2))
            vertical_padding = abs(round((self.final_resolution["height"] - self.base_resolution["height"]) // 2))
            # Used in screenshot[self.aspect_ratio_crop] to the effect of screenshot[vertical_padding:-vertical_padding,
            # horizontal_padding:-horizontal_padding]
            self.aspect_ratio_crop = np.ix_([vertical_padding, -vertical_padding],
                                            [horizontal_padding, -horizontal_padding])

        self.screenshot_region = (0, 0, self.final_resolution["width"], self.final_resolution["height"])
        self.templates = {key: cv.cvtColor(cv.imread(os.path.join(template_path, f"t_{key}.png")), cv.COLOR_RGB2GRAY)
                          for key in self.COORDS}
        self.masks = {key: cv.cvtColor(cv.imread(os.path.join(template_path, f"m_{key}.png")), cv.COLOR_RGB2GRAY)
                      for key in self.MASK_NAMES}
        self.frame: np.ndarray = np.empty(shape=(0, 0), dtype=np.uint8)

    def start_capturing(self, target_fps: int = 60) -> None:
        self.screen.start(target_fps=target_fps, video_mode=True)

    def stop_capturing(self) -> None:
        self.screen.stop()

    def capture_frame(self) -> None:
        screenshot = self.screen.get_latest_frame()
        if self.aspect_ratio_mismatch:
            screenshot = screenshot[self.aspect_ratio_crop]
        if self.resolution_mismatch:
            screenshot = cv.resize(screenshot, (self.base_resolution["width"], self.base_resolution["height"]))
        self.frame = cv.cvtColor(screenshot, cv.COLOR_BGR2GRAY)

    def detect_single(self, template_name: str, threshold: float = 0.9, coord_override: Coord | None = None) -> bool:
        # Get detection coordinates
        if coord_override is not None:
            coord = coord_override
        else:
            coord = self.COORDS[template_name]
        # Get detection offsets
        offsets = [(0, 0)]
        if coord.offsets is not None:
            offsets.extend(coord.offsets)
        # Check each offset
        template = self.templates[template_name]
        height = template.shape[0] + coord.add_height
        width = template.shape[1] + coord.add_width
        for offset in offsets:
            top = coord.top + offset[0]
            left = coord.left + offset[1]
            cropped_frame = self.frame[top:top + height, left:left + width]
            mask = self.masks.get(template_name, None)
            result = cv.matchTemplate(cropped_frame, template, cv.TM_CCOEFF_NORMED, mask=mask)
            if np.nanmax(result) > threshold:
                return True
        return False
