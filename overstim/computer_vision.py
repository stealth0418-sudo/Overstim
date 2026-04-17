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

import logging
import os

import cv2
import dxcam
import numpy

from .data import TEMPLATES_DICT, TEMPLATES, HEROES
from .model import Template, BASE_HEIGHT_PX, CONTROLLER_OFFSET, TemplateInfo, BASE_WIDTH_PX
from .utils import Config


class ComputerVision:
    def __init__(self, config: Config, template_path: str) -> None:
        self.config = config

        # Log the user's GPUs and monitors
        get_gpu_list()
        get_monitor_list()

        # Create the camera and log its dimensions
        self.camera = dxcam.create(self.config.gpu_id, self.config.monitor_id, max_buffer_len=1)
        logging.info(f"Detected monitor resolution {self.camera.width}x{self.camera.height} "
                     f"and aspect ratio {self.camera.width / self.camera.height:.3f}:1")

        # Prepare the template images
        self.template_images: dict[str, numpy.ndarray] = {}
        self.mask_images: dict[str, numpy.ndarray | None] = {}
        for template in TEMPLATES:
            if template.teammate:
                image_names = [template.name[:-8] + hero for hero in HEROES.keys()]
            else:
                image_names = [template.name]
            for image_name in image_names:
                # Template
                template_filename = os.path.join(template_path, f"{image_name}.png")
                assert os.path.isfile(template_filename), f"File not found: {template_filename}"
                template_image = cv2.imread(template_filename, cv2.IMREAD_GRAYSCALE)
                assert template_image is not None, f"Failed to read template: {template_filename}"
                if template.enemy_ui_color_inverted and self.config.enemy_ui_color_inverted or \
                        template.friendly_ui_color_inverted and self.config.friendly_ui_color_inverted:
                    template_image = cv2.bitwise_not(template_image)
                self.template_images[image_name] = template_image
                # Mask
                mask_filename = os.path.join(template_path, f"{image_name}_mask.png")
                if os.path.isfile(mask_filename):
                    mask_image = cv2.imread(mask_filename, cv2.IMREAD_GRAYSCALE)
                    assert mask_image is not None, f"Failed to read mask: {mask_filename}"
                else:
                    mask_image = None
                self.mask_images[image_name] = mask_image
                # logging.debug(f"Loaded template: {image_name}, mask: {mask_image is not None}")

        # Temporary data, resets for each frame
        self.frame: numpy.ndarray = numpy.empty(shape=(0, 0), dtype=numpy.uint8)
        self.low_priority_timer: float = 0.0
        self.detections_frame: dict[str, TemplateInfo] = {}

    def start_capturing(self) -> None:
        self.camera.start(target_fps=self.config.max_refresh_rate, video_mode=True)

    def stop_capturing(self) -> None:
        self.camera.stop()
        self.camera.release()
        # Close preview window
        if self.config.preview_window:
            cv2.destroyAllWindows()

    def wait_for_frame(self, current_time: float) -> None:
        # Get the latest frame
        # Try multiple times to work around a case where DXcam returns None and prints this warning:
        # Desktop duplication access loss/system transition detected (HRESULT=0x887A0026). Triggering output-change recovery.
        frame_or_none: numpy.ndarray | None = None
        tries_num = 0
        while frame_or_none is None and tries_num < 5:
            frame_or_none = self.camera.get_latest_frame()
            tries_num += 1
        if tries_num > 1:
            logging.warning(f"Retried {tries_num} times to get frame")
        assert frame_or_none is not None, "Failed to get frame (None)"
        assert isinstance(frame_or_none, numpy.ndarray), f"Failed to get frame ({type(frame_or_none).__name__})"
        self.frame = frame_or_none
        # Workaround for DXCamera returning too large image for some resolutions
        if self.frame.shape[1] != self.camera.width or self.frame.shape[0] != self.camera.height:
            self.frame = self.frame[:self.camera.height, :self.camera.width]
        # Make sure the frame has the correct size
        assert self.frame.shape[1] == self.camera.width
        assert self.frame.shape[0] == self.camera.height
        # Drop old detection results
        if drop_low_priority_detections := (current_time - self.low_priority_timer >
                                            1.0 / self.config.low_priority_refresh_rate):
            self.low_priority_timer = current_time
        if drop_low_priority_detections:
            self.detections_frame.clear()
        else:
            for template in TEMPLATES:
                if not template.low_priority and template.name in self.detections_frame:
                    del self.detections_frame[template.name]

    def capture_frame(self) -> None:
        # Apply the selected screen region
        if len(self.config.screen_region) == 4:
            left, top, right, bottom = self.config.screen_region
            self.frame = self.frame[top:bottom, left:right]
        elif len(self.config.screen_region) == 2:
            horizontal, vertical = self.config.screen_region
            self.frame = self.frame[
                vertical:-vertical if vertical > 0 else self.frame.shape[0],
                horizontal:-horizontal if horizontal > 0 else self.frame.shape[1]]
        # Show preview window with original
        if self.config.preview_window:
            preview = cv2.resize(self.frame, (self.frame.shape[1] // 4, self.frame.shape[0] // 4))
            preview = cv2.cvtColor(preview, cv2.COLOR_RGB2BGR)
            cv2.imshow("OverStim Preview Original", preview)
        # Scale the frame to the target height
        if self.frame.shape[0] != BASE_HEIGHT_PX or self.frame.shape[1] != BASE_WIDTH_PX:
            base_aspect = BASE_WIDTH_PX / BASE_HEIGHT_PX
            frame_aspect = self.frame.shape[1] / self.frame.shape[0]
            if frame_aspect >= base_aspect:
                scale_factor = BASE_HEIGHT_PX / self.frame.shape[0]
                target_width_px = int(self.frame.shape[1] * scale_factor)
                target_size_px = target_width_px, BASE_HEIGHT_PX
            else:
                scale_factor = BASE_WIDTH_PX / self.frame.shape[1]
                target_height_px = int(self.frame.shape[0] * scale_factor)
                target_size_px = BASE_WIDTH_PX, target_height_px
            self.frame = cv2.resize(self.frame, target_size_px)
            assert self.frame.shape[0] == target_size_px[1]
            assert self.frame.shape[1] == target_size_px[0]
        # Convert color to grayscale
        self.frame = cv2.cvtColor(self.frame, cv2.COLOR_BGR2GRAY)
        # Show preview window
        if self.config.preview_window:
            preview = cv2.resize(self.frame, (self.frame.shape[1] // 4, self.frame.shape[0] // 4))
            cv2.imshow("OverStim Preview Processed", preview)
            cv2.waitKey(1)

    def _detect(self, template: Template, teammate_hero: str, current_time: float) -> TemplateInfo:
        score = 0.0
        detections = 0
        if template.teammate:
            image_name = template.name[:-8] + teammate_hero
        else:
            image_name = template.name
        template_image = self.template_images[image_name]
        mask_image = self.mask_images[image_name]
        height_px = template_image.shape[0] + template.add_size_px[1]
        width_px = template_image.shape[1] + template.add_size_px[0]
        for point in template.points:
            frame_x_px = point.frame_x_px(self.frame.shape[1])
            frame_y_px = point.frame_y_px(self.frame.shape[0])
            if self.config.using_controller and template.controller_offset:
                frame_x_px += CONTROLLER_OFFSET[0]
                frame_y_px += CONTROLLER_OFFSET[1]
            cropped_frame = self.frame[frame_y_px:frame_y_px + height_px, frame_x_px:frame_x_px + width_px]
            result = cv2.matchTemplate(cropped_frame, template_image, cv2.TM_CCOEFF_NORMED, None, mask_image)
            if numpy.isnan(result).any():
                continue
            score_ = float(numpy.nanmax(result))
            score = max(score_, score)
            if score_ > template.threshold:
                detections += 1
                if not template.detect_multiple:
                    break
        # Done
        return TemplateInfo(
            score=score,
            detections=detections,
            time_secs=current_time,
            age_secs=0.0)

    def detect(self, template_name: str, teammate_hero: str, current_time: float) -> TemplateInfo:
        # Return the detection of the cache for this frame if possible
        if template_name in self.detections_frame:
            return self.detections_frame[template_name]
        # Get template object
        template = TEMPLATES_DICT[template_name]
        # Make a detection
        template_info = self._detect(template, teammate_hero, current_time)
        self.detections_frame[template_name] = template_info
        # Done
        return template_info


def get_gpu_list() -> list[str]:
    # This function must not raise an exception and return at least one entry
    try:
        device_info = str(dxcam.device_info())  # Returns a string
        gpu_list = _parse_dxcam_list(device_info)
        assert gpu_list, "No GPU found"
    except Exception:
        logging.exception("Failed to get GPU list")
        gpu_list = ["Default"]
    logging.info(f"Detected graphics cards: {gpu_list}")
    return gpu_list


def get_monitor_list() -> list[str]:
    # This function must not raise an exception and return at least one entry
    try:
        output_info = str(dxcam.output_info())  # Returns a string
        monitor_list = _parse_dxcam_list(output_info)
        assert monitor_list, "No Monitor found"
    except Exception:
        logging.exception("Failed to get monitor list")
        monitor_list = ["Default"]
    logging.info(f"Detected monitors: {monitor_list}")
    return monitor_list


def _parse_dxcam_list(text: str) -> list[str]:
    result: list[str] = []
    for line in text.split("\n"):
        line = line.strip()
        if line:
            result.append(line)
    return result
