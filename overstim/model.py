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
import json
from typing import NamedTuple

from .utils import format_enum, format_float


# TEMPLATE #############################################################################################################

BASE_WIDTH_PX = 1920
BASE_HEIGHT_PX = 1080
CONTROLLER_OFFSET = (-18, -1)


class ReferenceX(enum.Enum):
    LEFT = 1
    CENTER = 2
    RIGHT = 3


class ReferenceY(enum.Enum):
    TOP = 1
    CENTER = 2
    BOTTOM = 3


class Point(NamedTuple):
    base_x_px: int
    base_y_px: int
    reference_x: ReferenceX
    reference_y: ReferenceY

    def frame_x_px(self, frame_width_px: int) -> int:
        if self.reference_x is ReferenceX.LEFT:
            reference_base_px = 0
            reference_frame_px = 0
        elif self.reference_x is ReferenceX.CENTER:
            reference_base_px = BASE_WIDTH_PX // 2
            reference_frame_px = frame_width_px // 2
        elif self.reference_x is ReferenceX.RIGHT:
            reference_base_px = BASE_WIDTH_PX
            reference_frame_px = frame_width_px
        else:
            raise RuntimeError(f"Invalid reference x: {self.reference_x}")
        offset_px = self.base_x_px - reference_base_px
        return reference_frame_px + offset_px

    def frame_y_px(self, frame_height_px: int) -> int:
        if self.reference_y is ReferenceY.TOP:
            reference_base_px = 0
            reference_frame_px = 0
        elif self.reference_y is ReferenceY.CENTER:
            reference_base_px = BASE_HEIGHT_PX // 2
            reference_frame_px = frame_height_px // 2
        elif self.reference_y is ReferenceY.BOTTOM:
            reference_base_px = BASE_HEIGHT_PX
            reference_frame_px = frame_height_px
        else:
            raise RuntimeError(f"Invalid reference y: {self.reference_y}")
        offset_px = self.base_y_px - reference_base_px
        return reference_frame_px + offset_px


class Template(NamedTuple):
    name: str
    points: tuple[Point, ...] = ()
    controller_offset: bool = False
    add_size_px: tuple[int, int] = (0, 0)
    detect_multiple: bool = False
    threshold: float = 0.9
    low_priority: bool = False
    enemy_ui_color_inverted: bool = False
    friendly_ui_color_inverted: bool = False
    teammate: bool = False


class TemplateInfo(NamedTuple):
    score: float
    detections: int
    time_secs: float
    age_secs: float


# RESPONSE #############################################################################################################

class ResponseType(enum.Enum):
    CONSTANT = 1
    PATTERN = 2
    SILENCE = 3


class Vibration(NamedTuple):
    intensity: float
    duration: float

    def __str__(self) -> str:
        return f"{self.intensity * 100:.0f}% {format_float(self.duration)}s"

    @classmethod
    def from_str(cls, value: str) -> "Vibration":
        parts = value.split(" ")
        parts = [part.strip().strip("%s") for part in parts]
        parts = [part for part in parts if part]
        return cls(intensity=float(parts[0]) / 100.0,
                   duration=float(parts[1]))


class Pattern(list[Vibration]):
    def __str__(self) -> str:
        return ", ".join(str(vibration) for vibration in self)

    @classmethod
    def from_str(cls, value: str) -> "Pattern":
        pattern = cls()
        for part in value.split(","):
            part = part.strip()
            if part:
                pattern.append(Vibration.from_str(part))
        return pattern

    @property
    def short_str(self) -> str:
        max_items = 2
        text = " ".join(f"{vibration.intensity * 100:.0f}%" for vibration in self[:max_items])
        if len(self) > max_items:
            text += " ..."
        return text

    @property
    def duration(self) -> float:
        return sum(vibration.duration for vibration in self)


class Response(NamedTuple):
    type: ResponseType = ResponseType.CONSTANT
    intensity: float = 0.1
    duration: float = 1.0
    pattern: Pattern = Pattern()
    pattern_loop: int = 1
    disconnect_buffer_secs: float = 0.0

    def __str__(self) -> str:
        response_dict = self._asdict()
        response_dict["type"] = self.type.name
        response_dict["pattern"] = [vibration._asdict() for vibration in self.pattern]
        return json.dumps(response_dict)

    @classmethod
    def from_str(cls, value: str, default: "Response") -> "Response":
        response_dict = json.loads(value)
        pattern = Pattern(Vibration(intensity=vibration_dict["intensity"],
                                    duration=vibration_dict["duration"])
                          for vibration_dict in response_dict["pattern"])
        response = cls(
            type=ResponseType[response_dict["type"]] if "type" in response_dict else default.type,
            intensity=response_dict.get("intensity", default.intensity),
            duration=response_dict.get("duration", default.duration),
            pattern=pattern,
            pattern_loop=response_dict.get("pattern_loop", default.pattern_loop),
            disconnect_buffer_secs=response_dict.get("disconnect_buffer_secs", default.disconnect_buffer_secs))
        response.validate()
        return response

    @property
    def vibe_str(self) -> str:
        if self.type is ResponseType.CONSTANT:
            return f"{self.intensity * 100:.0f}%"
        if self.type is ResponseType.PATTERN:
            return self.pattern.short_str
        if self.type is ResponseType.SILENCE:
            return format_enum(self.type)
        return ""

    @property
    def duration_str(self) -> str:
        if self.type in [ResponseType.CONSTANT, ResponseType.SILENCE]:
            return f"{format_float(self.duration)} secs"
        if self.type is ResponseType.PATTERN:
            return f"{self.pattern_loop} loops"
        return ""

    def validate(self) -> None:
        if self.type is ResponseType.PATTERN:
            assert self.pattern.duration > 0.0, "The pattern is empty or too short."

    def get_intensity(self, timestamp: float, unlimited: bool) -> float | None:
        if self.type is ResponseType.CONSTANT:
            if timestamp < self.duration or unlimited:
                return self.intensity
        if self.type is ResponseType.PATTERN:
            pattern_duration = self.pattern.duration
            repetition, position = divmod(timestamp, pattern_duration)
            if repetition < self.pattern_loop or unlimited:
                split = 0.0
                for vibration in self.pattern:
                    if split + vibration.duration > position:
                        return vibration.intensity
                    split += vibration.duration
        if self.type is ResponseType.SILENCE:
            if timestamp < self.duration or unlimited:
                return -1.0
        return None


# TRIGGER ##############################################################################################################

class Hero(enum.Enum):
    MERCY = 1
    KIRIKO = 2
    JUNO = 3
    LUCIO = 4
    ZENYATTA = 5
    BRIGITTE = 6
    BAPTISTE = 7
    OTHER = 8


class Trigger(NamedTuple):
    name: str
    setting: str
    hero: Hero | None
    templates: tuple[str, ...]
    conditional: bool
    expiry_secs: float
    default_enabled: bool
    default_response: Response


class TriggerInfo(NamedTuple):
    detections: int = 0
    triggers: int = 0
    intensities: list[float] = []


# CONTROLLER ###########################################################################################################

class ControllerInfo(NamedTuple):
    modifier: float = 0.0
    vibe_intensity: float = 0.0
    current_hero: Hero = Hero.OTHER
    devices_connected: int = 0
    fps: int = 0
    calculation_time: float = 0.0
    trigger_infos: dict[str, TriggerInfo] = {}
    template_infos: dict[str, TemplateInfo] = {}
