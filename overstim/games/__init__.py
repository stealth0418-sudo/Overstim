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

from .base import GameConfig
from .overwatch import CONFIG as OVERWATCH_CONFIG
from .valorant import CONFIG as VALORANT_CONFIG

# Available games
GAMES: dict[str, GameConfig] = {
    "Overwatch": OVERWATCH_CONFIG,
    "Valorant": VALORANT_CONFIG,
}

# Default game
DEFAULT_GAME = "Overwatch"

__all__ = [
    "GameConfig",
    "GAMES",
    "DEFAULT_GAME",
    "OVERWATCH_CONFIG",
    "VALORANT_CONFIG",
]
