# OverStim

![Overstim icon](assets/icon.ico)

[Download](https://codeberg.org/pharmercy/OverStim/releases) • [Getting started](#getting-started)

OverStim controls your vibrator or sex toy based on what's happening in Overwatch 2, using computer vision. It has a
bunch of configurable options for different heroes. You need [Intiface Central](https://intiface.com/central/) running
at the same time. To our best knowledge, it won't trigger anticheat, because all it's doing is recording the screen like
Discord screenshare and OBS do.

OverStim was originally created and maintained by [cryo-es](https://github.com/cryo-es/OverStim). As of May 2025, the
development and maintenance have been taken over by Pharmercy69. Check out the [changelog](CHANGELOG.md) to see what's
new.

![Screenshot](assets/screenshot.png)

## Features

 The vibration response can be customized by selecting a constant vibration value, a vibration pattern, or a punishing
 silence that disables all vibration. Each trigger can also be disabled individually. These are the available triggers
 and the default settings:

| Hero     | Trigger               | Vibe    | Duration |
|----------|-----------------------|---------|----------|
| Mercy    | Resurrect             | 100%    | 4 secs   |
| Mercy    | Heal Beam             | 10%     |          |
| Mercy    | Damage Beam           | 30%     |          |
| Juno     | Glide Boost           | Pattern |          |
| Juno     | Pulsar Torpedoes Lock | Pattern |          |
| Juno     | Pulsar Torpedoes Fire | 100%    |          |
| Lucio    | Healing Song          | 15%     |          |
| Lucio    | Speed Song            | 30%     |          |
| Zenyatta | Harmony Orb           | 15%     |          |
| Zenyatta | Discord Orb           | 20%     |          |
| All      | Elimination           | 30%     | 6 secs   |
| All      | Assist                | 15%     | 3 secs   |
| All      | Save                  | 50%     | 4 secs   |
| All      | Hacked By Sombra      | Silence | 6 secs   |
| All      | Beamed By Mercy       | 30%     |          |
| All      | Orbed By Zenyatta     | 30%     |          |

### Known issues

There are some important known issues:

- The text language in the game settings of Overwatch in the Battle.net launcher must be set to English. 
- The aspect ratio in the Overwatch video settings must be set to 16:9, even when your monitor has a different aspect
  ratio.
- The display mode in the Overwatch video settings must be set to fullscreen or borderless windowed.
- If some abilities are still not detected, please [report the problem](#how-to-report-a-problem). It could be that a
  controller or certain hero perks cause problems.
- High latency to the game server causes Mercy's beam to reconnect to people slower when switching beam types. This can
  cause temporary gaps in vibration.
- Only Windows is officially supported.

## Getting started

1. Download and install [Intiface Central](https://intiface.com/central/).
2. Download the [newest release](https://codeberg.org/pharmercy/OverStim/releases).
3. Run the downloaded installer `OverStim X.Y.Z.exe`.
4. Read the notes below before starting anything.
5. Open Intiface Central.
6. In Intiface Central, click the big play button in the top left (Start Server).
7. Launch OverStim from your Windows start menu.
8. In OverStim, click "Start".
9. In OverStim, select the hero you're playing.

### Intiface central

Every time you use OverStim, you must also launch Intiface Central and start the Intiface server by clicking the big
blue play button. This must be done before clicking the Start button in OverStim. If you just want to test OverStim
without controlling any toys, you can set `USING_INTIFACE = False` in the configuration and start without Intiface
Central.

### Emergency keyboard shortcut

The emergency stop key combo is Ctrl-Shift-Windows. For most people, these are the three bottom-left keys on their
keyboard. If you panic, just smack that corner of your keyboard. **Please test the emergency stop to make sure it works
on your computer before relying on it.**

### Customizing the vibration

To customize the vibration for a trigger, double-click on the entry in the list. Here you can choose between a constant
vibration or a pattern, and change the intensity. You can also select a punishing silence that disables all vibration.
The checkboxes disable the corresponding triggers.

The pattern is a list of intensity and duration pairs and currently must be entered in a text field.  
Example: 20% 2.5s, 65% 1s, 5% 4s  
Equivalent short notation: 20 2.5, 65 1, 5 4

Finally, there are more advanced settings behind the "Settings" button at the top. The most important one is the **Max
Vibe Intensity**, in case your toy is too powerful and 100% intensity is too much. You can use this setting to limit
the maximum vibration intensity.

### Anticheat

To our best knowledge, OverStim will _not_ be falsely detected as cheat software by Blizzard. It does not hook into
memory or the game code. It does not modify game files. It does not automatically generate any input to the game. It
does not give you a competitive advantage. It only watches the screen (like Discord screenshare and OBS do) and uses
image recognition to detect what's happening in the game.

### Antivirus

Since OverStim is not used by that many people, it can trigger a warning by Windows Defender SmartScreen. This is
expected can be skipped by clicking "More Info" and then "Run Anyway".

There are no known cases of OverStim getting flagged as malware. If you experience this, it is recommended to
double-check with a developer or the community.

The source code is publicly available. If you are familiar with Python programming and want to know exactly what
OverStim does, feel free to have a look inside and learn [how to run the program from source](#how-to-run-the-program-from-source).

## Contact and Community

The project homepage is [https://codeberg.org/pharmercy/OverStim](https://codeberg.org/pharmercy/OverStim). Here you
can also find the [issues page](https://codeberg.org/pharmercy/OverStim/issues) with planned enhancements and
known bugs.

You can find the official community space in
[Furimanejo's Discord server, in the channel #overstim](https://discord.gg/anBr78dG2z). Feedback, bug reports,
feature requests, and ideas are all encouraged and very welcome. Contributions will be considered, please get in touch
first.

### How to report a problem

Check if your problem is listed in the [known issues](#contact-and-community) section. Please feel free to always report
a problem anyway, so bug fixes can be prioritized. You can report a problem in the community space mentioned above, or
by creating a new issue. In any case, make sure to include the following information:

- Screenshot of Overwatch video settings
- Screenshot of Overwatch in-game where you experience the problem
- OverStim log files (click the "Log" button to see them)  
  The log files will contain your Windows account username. You can redact it with the Replace function of your text
  editor before sending them.

## Developer notes
### How to run the program from source

1. Clone the repository:
   ```shell
   git clone https://codeberg.org/pharmercy/OverStim.git
   cd OverStim
   ```

2. Set up a virtual environment:
   ```shell
   python -m venv venv
   venv\Scripts\activate
   ```

3. Install dependencies:
   ```shell
   pip install -r requirements.txt
   ```

4. Run the program:
   ```shell
   python OverStim.pyw
   ```

### How to create an executable and an installer

1. Install PyInstaller:
   ```shell
   pip install pyinstaller
   ```

2. Install Inno Setup after downloading it from the [official website](http://www.jrsoftware.org/isinfo.php).

3. Add the Inno Setup installation directory to the `Path` variable. In the Windows start menu, open "Edit environment
   variables for your account". Select `Path` and click "Edit...". Click "New" and enter
   `C:\Program Files (x86)\Inno Setup 6`. Click OK two times.

4. Update the version number in `overstim\version.txt`, if desired.

5. Run the build script which will call PyInstaller and Inno Setup:
   ```shell
   build_and_package.bat
   ```

The executable will be located in the `dist` directory. Temporary files will be located in the `build` directory. The
installer will be located in the `output` directory.

## Copyright

OverStim - Controls sex toys based on the game Overwatch 2  
Copyright © 2023-2025 cryo-es  
Copyright © 2024-2025 Pharmercy69 <pharmercy69@protonmail.ch>

## License

![AGPLv3 with text](assets/agplv3-with-text-162x68.png)

This program is free software: you can redistribute it and/or modify it under the terms of the GNU Affero General Public
License as published by the Free Software Foundation, either version 3 of the License, or (at your option) any later
version.

This program is distributed in the hope that it will be useful, but WITHOUT ANY WARRANTY; without even the implied
warranty of MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the GNU Affero General Public License for more
details.

You should have received a [copy](LICENSE.md) of the GNU Affero General Public License along with this program. If not,
see [www.gnu.org/licenses/](https://www.gnu.org/licenses/).

## Acknowledgements

This project is possible thanks to the following awesome open-source software:

- [Buttplug](https://buttplug.io/) - sex toy control project
- [Intiface Central](https://intiface.com/central/) - hub for intimate hardware access
- [buttplug-py](https://github.com/Siege-Wizard/buttplug-py) - client of the Buttplug sex toy control protocol
- [DXCam-CPP](https://github.com/Fidelxyz/DXCam-CPP) - high performance screen capturing library
- [OpenCV](https://opencv.org/) - open computer vision library
- [Qt](https://www.qt.io/qt-for-python) - application framework for graphical user interfaces
- [numpy](https://numpy.org/) - fundamental package for scientific computing
- [PyInstaller](https://pyinstaller.org/) - bundles Python applications and dependencies
- [Inno Setup](https://jrsoftware.org/isinfo.php) - installer for Windows programs
- [Python](https://www.python.org/) - programming language
