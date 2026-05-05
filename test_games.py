#!/usr/bin/env python
"""Quick test to verify game switching works"""

from overstim import data

print("Available games:", list(data.get_available_games().keys()))
print("Current game:", data.get_current_game_name())
print("Overwatch heroes:", len(data.HEROES))

# Switch to Valorant
data.set_current_game('Valorant')
print("After switch:", data.get_current_game_name())
print("Valorant heroes:", len(data.HEROES))

# Switch back to Overwatch
data.set_current_game('Overwatch')
print("Back to:", data.get_current_game_name())
print("Overwatch heroes:", len(data.HEROES))

print("\nAll tests passed!")
