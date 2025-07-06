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
from typing import NamedTuple

import cv2
import dxcam_cpp
import numpy

from .data import TEMPLATES_DICT
from .model import Template
from .utils import Config


class Resolution(NamedTuple):
    width: int
    height: int


class ComputerVision:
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

        # Prepare the template images
        self.template_images = {}
        for key, template in TEMPLATES_DICT.items():
            if template.color_check is None:
                filename = os.path.join(template_path, f"t_{key}.png")
                template_image = cv2.imread(filename, cv2.IMREAD_GRAYSCALE)
                assert template_image is not None, f"Failed to read template {filename}"
            else:
                template_image = numpy.empty((0, 0), dtype=numpy.uint8)
            self.template_images[key] = template_image

        # Temporary data, resets for each frame
        self.frame: numpy.ndarray = numpy.empty(shape=(0, 0), dtype=numpy.uint8)
        self.detections: dict[str, tuple[int, float | None]] = {}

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
        self.detections.clear()
        # Workaround for DXCamera returning too large image for some resolutions
        # https://github.com/Fidelxyz/DXCam-CPP/issues/10
        if self.frame.shape[1] != self.base_resolution.width or self.frame.shape[0] != self.base_resolution.height:
            self.frame = self.frame[:self.camera.height, :self.camera.width]
        # Make sure the frame has the correct size
        assert self.frame.shape[1] == self.camera.width
        assert self.frame.shape[0] == self.camera.height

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

    def _detect(self, template: Template) -> tuple[int, float]:
        count = 0
        score = 0.0
        template_image = self.template_images[template.name]
        height = template_image.shape[0] + template.add_size_px[1]
        width = template_image.shape[1] + template.add_size_px[0]
        for point in template.points_px:
            left, top = point
            if template.color_check is None:
                cropped_frame = self.frame[top:top + height, left:left + width]
                result = cv2.matchTemplate(cropped_frame, template_image, cv2.TM_CCOEFF_NORMED)
                score_ = float(numpy.nanmax(result))
            else:
                color = self.frame[top, left] / 255.0
                score_ = 1.0 - abs(color - template.color_check)
            score = max(score_, score)
            if score_ > template.threshold:
                count += 1
                if not template.detect_multiple:
                    break
        # Done
        return count, score

    def detect(self, template_name: str) -> tuple[int, float | None]:
        # Get template object
        template = TEMPLATES_DICT[template_name]
        # Skip templates that depend on other
        if template.depends_on_template is not None and self.detect(template.depends_on_template)[0] <= 0:
                self.detections[template_name] = (0, None)
        # Make detection if not in cache
        if template_name not in self.detections:
            self.detections[template_name] = self._detect(template)
        # Done
        return self.detections[template_name]
