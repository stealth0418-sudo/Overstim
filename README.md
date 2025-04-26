# OverStim Ultra

> [!NOTE]
> OverStim Ultra is a fork of [OverStim](https://github.com/cryo-es/OverStim) by
> [cryo-es](https://github.com/cryo-es?tab=repositories).

[Click here for download instructions](https://github.com/cryo-es/OverStim/releases)

Controls your vibrator/vibrating toy based on what's happening in Overwatch 2, using computer vision. Won't trigger anticheat, because all it's doing is recording the screen like Discord screenshare and OBS does.

Requires [Intiface Central](https://intiface.com/central/)  if you want to use it with a toy.

Default Settings (all triggers can be disabled or have their intensities/durations changed in the config):
- **Elimination:** +30% intensity for 6 seconds
- **Assist:** +15% intensity for 3 seconds
- **Lucio:**
  - **Healing song:** +15% intensity (or custom pattern) while active
  - **Speed song:** +30% intensity (or custom pattern) while active
- **Mercy:**
  - **Resurrect:** +100% intensity for 4 seconds
  - **Heal beam:** +10% intensity while active
  - **Damage boost beam:** +30% intensity while active
- **Zenyatta:**
  - **Harmony orb:** +15% intensity while active
  - **Discord orb:** +20% intensity while active
- **Hacked by Sombra:** Disable all vibration (optionally, let Sombra control the intensity with a preset pattern)

Optional Settings (all disabled by default):
- **Saved someone:** +50% intensity for 4 seconds
- **Being beamed by Mercy:** +30% intensity while active
- **Being orbed by Zenyatta:** +30% intensity while active

Known Issues:
- Doesn't work at aspect ratios other than 16:9.
- Some features don't work with colourblind settings enabled.
- Some features don't work with controller keybinds (detection of some abilities, maybe more).
- High latency to the game server causes Mercy's beam to reconnect to people slower when switching beam types. This can cause temporary gaps in vibration.
- Only Windows is officially supported (I will provide limited assistance if you want to add Linux support or create a Linux version).

## Read before using

Thanks for helping test OverStim!

Every time you launch OverStim, you must first launch Intiface Central and start the Intiface server by clicking the big blue play button. This must be done before opening OverStim.

The emergency stop key combo is CTRL-SHIFT-WINDOWS. For most people, these are the three bottom left keys on their keyboard. If you panic, just smack that corner of your keyboard.
PLEASE TEST THE EMERGENCY STOP TO MAKE SURE IT WORKS ON YOUR COMPUTER BEFORE RELYING ON IT.

Before running OverStim for the first time, you should open the config file to see what's inside.
OverStim is highly customizable. Some features come disabled by default, and all features can be tweaked as per your preferences.
Settings you might want to change:

MAX_VIBE_INTENSITY:
If you have a powerful toy, 100% intensity might be too much.
You can use this setting to limit the maximum vibration intensity.
The example below shows how to limit it to 80%. Remember to change it in the config file, not here.
MAX_VIBE_INTENSITY = 0.8

We have an OverStim channel in this server: https://discord.gg/AVpcVhQQhu (graciously hosted by Furi; the developer of In Heat, Underwatch, and Buttplug of Legends. You can find their projects in there too!)
Feedback, bug reports, feature requests, and ideas are all encouraged and can be submitted via Discord or GitHub.
I'm currently trying to collect as many ideas as possible, so don't be shy! Our only limit is what can be visually detected. To see my future plans, check the pins in the Discord.

Known Issues:
- Some features don't work with colourblind settings enabled.
- Doesn't work at aspect ratios other than 16:9. The monitor needs to be in aspect ratio 16:9 as well.
- Only works when Overwatch is running on the first monitor.
- High latency to the game server causes Mercy's beam to reconnect to people slower when switching beam types. This can cause temporary gaps in vibration.
- Only Windows is officially supported (join the Discord if you want Linux support, one guy managed to get it working).

## How to report a problem

- Include a screenshot of your Overwatch video settings
- Include a copy of the log text displayed in the OverStim app

## Contact and Community

You can find the official community space in [Furimanejo's Discord server, in the channel #overstim-ultra](https://discord.gg/9zeMpZAb4Q).

## Copyright and License

    OverStim Ultra - Controls sex toys based on the game Overwatch 2
    Copyright (C) 2023-2025 cryo-es (also known as Xylopolis)
    Copyright (C) 2024-2025 Pharmercy (also known as Pharmercy69)
    
    This program is free software: you can redistribute it and/or modify
    it under the terms of the GNU Affero General Public License as
    published by the Free Software Foundation, either version 3 of the
    License, or (at your option) any later version.
    
    This program is distributed in the hope that it will be useful,
    but WITHOUT ANY WARRANTY; without even the implied warranty of
    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
    GNU Affero General Public License for more details.
    
    You should have received a copy of the GNU Affero General Public License
    along with this program.  If not, see <https://www.gnu.org/licenses/>.
