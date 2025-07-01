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
import logging
import os
from typing import NamedTuple

import cv2
import dxcam_cpp
import numpy

from .utils import Config


class Corner(enum.Enum):
    TOP_LEFT = 1
    TOP_RIGHT = 2
    BOTTOM_LEFT = 3
    BOTTOM_RIGHT = 4
    CENTER = 5


class Coord(NamedTuple):
    corner: Corner = Corner.TOP_LEFT
    points_px: tuple[tuple[int, int], ...] = ()
    add_size_px: tuple[int, int] = (0, 0)
    detect_multiple: bool = False
    threshold: float = 0.9
    color_check: float | None = None


class Resolution(NamedTuple):
    width: int
    height: int


class ComputerVision:
    COORDS: dict[str, Coord] = {
        "elimination": Coord(
            points_px=((833, 751), (833, 786), (833, 821)),
            add_size_px=(100, 0),
            detect_multiple=True,
            threshold=0.8),
        "assist": Coord(
            points_px=((833, 751), (833, 786), (833, 821)),
            add_size_px=(100, 0),
            detect_multiple=True,
            threshold=0.8),
        "save": Coord(
            points_px=((729, 751), (729, 786), (729, 821)),
            add_size_px=(125, 0),
            detect_multiple=True,
            threshold=0.8),
        "hacked": Coord(
            points_px=((172, 860),)),
        "being_beamed": Coord(
            points_px=((461, 763),)),
        "being_orbed": Coord(
            points_px=((465, 760),),
            add_size_px=(120, 0)),
        "endorsement": Coord(
            points_px=((73, 936), (73, 890), (73, 641), (73, 595))),
        "overtime": Coord(
            points_px=((903, 37),)),
        "victory": Coord(
            points_px=((1065, 458),),
            threshold=0.8),
        "defeat": Coord(
            points_px=((953, 459),),
            threshold=0.8),
        "killcam": Coord(
            points_px=((41, 89),)),
        "death_spec": Coord(
            points_px=((1416, 66),)),
        "mercy_resurrect_cd": Coord(
            # With controller, Flash Heal, both
            points_px=((1581, 931), (1563, 930), (1503, 928), (1485, 927),)),
        "mercy_flash_heal": Coord(
            # With controller
            points_px=((1581, 934), (1563, 930),)),
        "mercy_heal_beam": Coord(
            points_px=((807, 672),),
            threshold=0.8),
        "mercy_damage_beam": Coord(
            points_px=((1080, 673),),
            threshold=0.7),
        "juno_glide_boost": Coord(
            points_px=((1425, 929),),
            threshold=0.85),
        "juno_pulsar_torpedoes": Coord(
            points_px=((1581, 940),)),
        "juno_pulsar_torpedoes_fire": Coord(
            # Left and right muzzle flash
            points_px=((464, 346), (1456, 346)),
            threshold=0.98,
            color_check=1.0),
        "lucio_heal": Coord(
            points_px=((796, 668),)),
        "lucio_speed": Coord(
            points_px=((1093, 668),)),
        "zenyatta_harmony": Coord(
            points_px=((738, 954),)),
        "zenyatta_discord": Coord(
            points_px=((1157, 954),)),
        "mercy_staff": Coord(
            points_px=((1768, 958),)),
        "mercy_pistol": Coord(
            points_px=((1669, 946),)),
        "mercy_pistol_ult": Coord(
            points_px=((1669, 945),)),
        "juno_weapon": Coord(
            points_px=((1679, 950),)),
        "kiriko_weapon": Coord(
            points_px=((1682, 964),)),
        "lucio_weapon": Coord(
            points_px=((1702, 958),)),
        "zenyatta_weapon": Coord(
            points_px=((1717, 966),)),
        "brigitte_weapon": Coord(
            points_px=((1697, 958),)),
        "baptiste_weapon": Coord(
            points_px=((1722, 963),)),
    }

    def __init__(self, config: Config, template_path: str) -> None:
        self.config = config

        # Define the base screen resolution used for all detections
        self.base_resolution = Resolution(width=1920, height=1080)
        self.base_aspect_ratio = self.base_resolution.width / self.base_resolution.height

        # Detect the user's screen resolution
        self.camera = dxcam_cpp.create(self.config.gpu_id, self.config.monitor_id, max_buffer_len=1)
        self.user_resolution = Resolution(width=self.camera.width, height=self.camera.height)
        self.user_aspect_ratio = self.user_resolution.width / self.user_resolution.height
        logging.info(f"Detected monitor resolution {self.user_resolution} "
                     f"and aspect ratio {self.user_aspect_ratio:.3f}:1")

        # Enable frame cropping, if the users aspect ratio differs from the base aspect ratio
        self.horizontal_padding: int | None = None
        self.vertical_padding: int | None = None
        if self.user_aspect_ratio != self.base_aspect_ratio:
            logging.warning("Please ensure that your in-game aspect ratio is set to 16:9! "
                            "If it already is, disregard this message.")
            if self.user_aspect_ratio > self.base_aspect_ratio:
                new_width = int(self.user_resolution.height * self.base_aspect_ratio)
                self.horizontal_padding = (self.user_resolution.width - new_width) // 2
            else:
                new_height = int(self.user_resolution.width / self.base_aspect_ratio)
                self.vertical_padding = (self.user_resolution.height - new_height) // 2

        # Prepare the templates and the frame variable
        self.templates = {}
        for key, coord in self.COORDS.items():
            if coord.color_check is None:
                filename = os.path.join(template_path, f"t_{key}.png")
                template = cv2.imread(filename, cv2.IMREAD_GRAYSCALE)
                assert template is not None, f"Failed to read template {filename}"
            else:
                template = numpy.empty((0, 0), dtype=numpy.uint8)
            self.templates[key] = template
        self.frame: numpy.ndarray = numpy.empty(shape=(0, 0), dtype=numpy.uint8)

    def start_capturing(self, target_fps: int = 60) -> None:
        self.camera.start(target_fps=target_fps, video_mode=True)

    def stop_capturing(self) -> None:
        self.camera.stop()
        self.camera.release()
        # Close preview window
        if self.config.preview_window:
            cv2.destroyAllWindows()

    def wait_for_frame(self) -> None:
        self.frame = self.camera.get_latest_frame()
        # Workaround for DXCamera returning too large image for some resolutions
        # https://github.com/Fidelxyz/DXCam-CPP/issues/10
        self.frame = self.frame[:self.camera.height, :self.camera.width]
        assert self.frame.shape[0] == self.camera.height
        assert self.frame.shape[1] == self.camera.width

    def capture_frame(self) -> None:
        # Show preview window with original
        if self.config.preview_window:
            preview = cv2.resize(self.frame, (self.frame.shape[1] // 4, self.frame.shape[0] // 4))
            preview = cv2.cvtColor(preview, cv2.COLOR_RGB2BGR)
            cv2.imshow("OverStim Preview Original", preview)
        # Prepare the frame
        if self.horizontal_padding is not None:
            self.frame = self.frame[:, self.horizontal_padding:-self.horizontal_padding]
        elif self.vertical_padding is not None:
            self.frame = self.frame[self.vertical_padding:-self.vertical_padding, :]
        if self.frame.shape[1] != self.base_resolution.width or self.frame.shape[0] != self.base_resolution.height:
            self.frame = cv2.resize(self.frame, (self.base_resolution.width, self.base_resolution.height))
        self.frame = cv2.cvtColor(self.frame, cv2.COLOR_BGR2GRAY)
        # Show preview window
        if self.config.preview_window:
            preview = cv2.resize(self.frame, (self.frame.shape[1] // 4, self.frame.shape[0] // 4))
            cv2.imshow("OverStim Preview Processed", preview)
            cv2.waitKey(1)

    def detect(self, template_name: str) -> tuple[int, float]:
        # Get detection coordinates
        coord = self.COORDS[template_name]
        # Check each offset
        count = 0
        score = 0.0
        template = self.templates[template_name]
        height = template.shape[0] + coord.add_size_px[1]
        width = template.shape[1] + coord.add_size_px[0]
        for point in coord.points_px:
            left, top = point
            if coord.color_check is None:
                cropped_frame = self.frame[top:top + height, left:left + width]
                result = cv2.matchTemplate(cropped_frame, template, cv2.TM_CCOEFF_NORMED)
                score_ = float(numpy.nanmax(result))
            else:
                color = self.frame[top, left] / 255.0
                score_ = 1.0 - abs(color - coord.color_check)
            score = max(score_, score)
            if score_ > coord.threshold:
                count += 1
                if not coord.detect_multiple:
                    break
        # Done
        return count, score
