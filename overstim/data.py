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

"""
Game configuration and data module.

This module provides backwards compatibility by exposing game data for the currently selected game.
Use get_current_game_config() to get the active game configuration, and set_current_game(game_name)
to switch between games.
"""

from .games import GAMES, DEFAULT_GAME, GameConfig
from .model import Trigger

# Current game state
_current_game_name: str = DEFAULT_GAME


def set_current_game(game_name: str) -> None:
    """Switch to a different game configuration."""
    global _current_game_name
    if game_name not in GAMES:
        raise ValueError(f"Unknown game: {game_name}. Available games: {list(GAMES.keys())}")
    _current_game_name = game_name


def get_current_game_name() -> str:
    """Get the name of the currently active game."""
    return _current_game_name


def get_current_game_config() -> GameConfig:
    """Get the configuration for the currently active game."""
    return GAMES[_current_game_name]


def get_available_games() -> dict[str, GameConfig]:
    """Get all available game configurations."""
    return GAMES.copy()


def __getattr__(name: str):
    """Enable backwards-compatible access to game data as module-level variables."""
    config = get_current_game_config()
    
    if name == "HEROES":
        return config.heroes
    elif name == "TEMPLATES":
        return config.templates
    elif name == "TRIGGERS":
        return config.triggers
    elif name == "TRIGGERS_HERO_DICT":
        return config.triggers_hero_dict
    elif name == "TRIGGER_START":
        return config.start_trigger
    elif name == "HEROES_INV":
        return {v: k for k, v in config.heroes.items()}
    elif name == "TEMPLATES_DICT":
        return {template.name: template for template in config.templates}
    
    raise AttributeError(f"module '{__name__}' has no attribute '{name}'")
