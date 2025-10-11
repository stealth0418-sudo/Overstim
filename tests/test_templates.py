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

import os
import unittest

import cv2

from overstim.utils import Config
from overstim.computer_vision import ComputerVision
from overstim.data import TEMPLATES


class TemplateTests(unittest.TestCase):

    def test_detect(self) -> None:
        config = Config()
        computer_vision = ComputerVision(
            config=config,
            template_path=os.path.join('assets', 'templates'))
        for template in TEMPLATES:
            file_path = os.path.join('tests', 'screenshots', f'{template.name}.jpg')
            assert os.path.isfile(file_path), f'File not found: {file_path}'
            image = cv2.imread(file_path)
            assert image is not None, f'Failed to load image: {file_path}'
            computer_vision.frame = image
            computer_vision.capture_frame()
            template_info = computer_vision.detect(
                template_name=template.name,
                current_time=0.0)
            self.assertGreater(template_info.detections, 0, f'Failed to detect {template.name}')


if __name__ == "__main__":
    unittest.main()
