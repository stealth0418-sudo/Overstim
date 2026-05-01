# OverStim - Download

* [Download OverStim X.Y.Z](releases/OverStim_X.Y.Z.exe)
* [Download older releases](releases/)

## Release notes

### 2.9.0-dev - Unreleased

#### Improvements

- All UI colors are now supported by default. The settings for inverted UI color were removed.
- Added and updated permanently visible descriptions to the settings and trigger dialogs.

### 2.8.1 - 2026-04-17

#### New features

- Added triggers for Ana: Sleep Dart Hit, Biotic Grenade
- Added triggers for Lúcio: Amp It Up (Healing), Amp It Up (Speed)

#### Improvements

- Changed the UI to only show triggers for the selected hero.
- Added all six new heroes to the "Triggers Exclusive for Teammate" feature.

#### Bug fixes

- Reduced keyboard input lag while running OverStim, especially with a low Max Refresh Rate setting. This was done by
  replacing the library DXCam-CPP with DXcam.
- Fixed Juno Pulsar Torpedoes Fire trigger not working on aspect ratios other than 16:9.
- Fixed a bug where triggers during a silence cause vibration after the silence ends.
- Fixed detections for the newest game UI update: Flash Heal (keyboard/controller), Resurrect (controller), Protection
  Suzu, Swift Step, Glide Boost, Pulsar Torpedoes, "Triggers Exclusive for Teammate" feature

### 2.7.2 - 2026-02-21

#### Improvements

- Added an opt-in update check that notifies you when a new version of OverStim is available. It runs once a week when
  starting the program.

#### Bug fixes

- Fixed the detection of multiple triggers after the UI changed in a recent game update: Mercy Resurrect (Casting),
  Flash Heal, Kiriko Suzu, Swift Step, Juno Glide Boost, Pulsar Torpedoes (Fire), Hacked by Sombra, Spectating

### 2.6.2 - 2025-12-14

This update contains quality of life improvements and bug fixes.

#### New features

- Added keyboard shortcuts to start and stop OverStim while it is in the background. This way you don't have to Alt-Tab
  out of your game. Customize the keys in the settings and leave them empty to disable it. Default keyboard shortcuts:
    - Start OverStim: Ctrl + Shift + A
    - Stop OverStim: Ctrl + Shift + S
    - Stop and close OverStim: Ctrl + Shift + Windows
- Added a short vibe pattern when starting OverStim to confirm it is started and connected.

#### Improvements

- You can now select the monitor and the GPU by name from a list instead of entering the ID number.
- It is now possible to run OverStim only on a selected screen region. This is useful if you want the game running in a
  window or with black bars. At the moment you need to manually enter the values left, top, right, bottom (comma
  separated, y-axis from top to bottom). Alternatively enter two values for horizontal and vertical black bar widths.
  Leave empty to use the full screen.

#### Bug fixes

- Fixed the detection for aspect ratios that are narrower than 16:9 (like 16:10, 3:2, 4:3).
- Fixed the detection of the Kill Cam trigger (the UI changed in a recent game update).

### 2.5.9 - 2025-10-20

This one is for the Pocket Mercys and the Pocket Mercy enjoyers: You can now select a lucky teammate that will be your
only source of stimulation. If you enjoy this playstyle, I'm sure you will have a great time with this. Under the hood
it is detecting Mercy's user interface for the beam target as well as the hero name in the save notifications.

#### New features

- The new optional feature **Triggers Exclusive for Teammate** rewards a pocket playstyle by connecting the vibration to
  a specific teammate. If you enable the checkbox, it will only vibrate if the abilities are applied on the selected
  teammate. Otherwise, it vibrates for all teammates as before.
    - The target teammate must be selected based on their hero.
    - Supported triggers for Mercy: Resurrect, Flash Heal, Healing Beam, Damage Beam, Assist (not Resurrect Casting, so
      you might choose to disable that)
    - Supported triggers for all heroes: Save

#### Bug fixes

- Fixed the detection of the Endorsement Received trigger. The location of the notification changed in a recent update.
- Fixed the vibration staying active after the trigger for it was disabled.

#### Technical changes

- The triggers Beamed by Mercy, Orbed by Zenyatta, and Overtime are now disabled by default. A higher number of active
  triggers could cause performance issues on some systems.
- Removed logging of each vibration intensity change to the log file. This can improve performance on some systems,
  because it was quite a lot of log messages.
- Reduced the default Max Refresh Rate from 30 to 25 to improve performance. If you observe performance issues, try even
  lower values.
- Added logging of connected devices, detection FPS, calculation time, Python version, platform info, machine type,
  processor name, and graphic card names to support debugging.
- The setting Show Debug Information now displays the template status in a separate table. One trigger can rely on
  multiple templates, so it makes more sense to list templates independently.

### 2.4.2 - 2025-08-10

#### Added

- The new setting **Stack Intensities** controls how intensities from different triggers are combined. If enabled, all
  triggers are added up (the default). If disabled, only the maximum intensity across all triggers is used. This can
  help to reduce overstimulation and keep high intensity triggers special.

#### Changed

- The new setting **Scale All Intensities** now provides an independent scaling factor; before it was linked to the Max
  Vibe Intensity setting.
- The redesigned settings dialog makes settings easier to find.

#### Fixed

- Juno's **Pulsar Torpedoes Fire** trigger now always activates after a target was locked, even when the ability is
  cancelled. This was done to increase detection reliability.
- Fixed the Elimination, Assist, and Save triggers when the UI Color is set to Yellow, Lime Green, or Neon Blue. In this
  case you need to configure the new settings **Enemy UI Color Inverted** and **Friendly UI Color Inverted**
  appropriately.

### 2.3.1 - 2025-07-11

#### Added

- New setting **Actuator Index Filter** to select one or more specific actuators to be used. Indices start counting
  at 0. Leave empty to use all actuators (the default).

### 2.2.9 - 2025-07-11

#### Added

- New Mercy trigger: **Resurrect Casting**
- New Kiriko triggers: **Protection Suzu**, **Swift Step**
- New general triggers: **Overtime**
- Added **Reset** buttons to the settings dialog and to individual trigger options.
- Added a new setting **Show Debug Information** to display the status of the computer vision routine.

#### Changed

- The **Disconnect buffer** setting has been moved from the settings menu to the individual trigger settings. The unit
  has been changed from frame count to seconds. It can be used to keep the vibration going for a short time after the
  trigger is over. This prevents pauses in vibration at the cost of reduced responsiveness. By default, it is enabled
  when switching between Mercy's beams, Lúcio's songs, or Zenyatta's orbs.
- When using a controller, you must now enable the appropriate setting **Using Controller**. For some reason (only)
  Mercy's ability buttons are shifted with controller button prompts.
- To improve performance, some low priority triggers (like Kill Cam or Hacked by Sombra) are detected at a reduced
  **Low Priority Refresh Rate**. It can be configured in the settings.

#### Removed

- Removed the reduction of the detection frame rate while the player is dead.

#### Fixed

- Fixed the detection of **Kill Cam** and **Spectating** triggers to silence everything.
- Fixed the detection of Mercy's **Flash Heal** when using a controller.
- Fixed the detection when playing on **in-game aspect ratios other than 16:9**. The in-game aspect ratio must now
  always be equal to the native aspect ratio of the monitor, so that the image does not have any black bars. This is
  only tested on a 21:9 ultrawide monitor; feedback for more non-standard aspect ratios is welcome.
- Fixed a bug that broke all detections on some monitor resolutions.
  ([DXCam-CPP #10](https://github.com/Fidelxyz/DXCam-CPP/issues/10))

### 2.1.3 - 2025-06-18

#### Fixed

- The emergency hotkey setting is now validated before it is saved. If an invalid hotkey string was saved before, the
  app is now starting with the default one instead of crashing.

### 2.1.2 - 2025-06-10

#### Added

- Added a trigger for receiving an endorsement.
- Added a trigger for Mercy's Flash Heal.
- For debug purposes, the setting "Preview window" was added to see what OverStim sees.
- Created a website for OverStim.

### 2.0.1 - 2025-05-31

#### Added

- All vibration settings can now be customized directly in the **new user interface** instead of the config file. The
  settings are applied instantly. Double-click on a trigger to change the vibration.
- With the new **modular response types**, you can now choose for each trigger between a Constant Vibration, a custom
  Vibration Pattern, or a punishing Silence that disables all vibration.
- Generic triggers (like Elimination, Assist, Save etc.) can now be customized for **each hero individually**. A use
  case would be to enable the Elimination trigger on damage focused heroes, and disable it on healing focused heroes.
- The **active triggers** are highlighted with a color and the live vibration value is displayed in the right column.
- Added a **Settings button** to configure all other more advanced settings in a dialog.
- Added a **Reset button** to restore vibration customization and settings to default values.
- Added a **status bar** that displays the detection frame rate (should be close to 30 FPS) and the calculation time per
  frame (should be below 30 ms).

#### Changed

- Juno's Glide Boost and Pulsar Torpedoes Fire triggers now have a fixed length.

#### Removed

- Removed the text log from the user interface. To access the log files, use the Log button instead.
- Completely removed the `config.ini` file.

#### Fixed

- Fixed detection of the Sombra hack.
- Improved the detection of Juno's Glide Boost and Pulsar Torpedoes. The detection is still sometimes incorrect and will
  be further improved in a future update.
- Removed heroes from selection list that do not have special triggers anyway (Babtiste, Brigitte, Kiriko).
- It is now possible to ignore the error "Another instance of the application is already running".

### 1.0.1 - 2025-05-11

#### Added

- Add vibration bar to visualize the current intensity.
- Added an installer.
- Added a logo.
- Added a log file, accessible with the "Log" button.
- Added an "Options" button to open the config file.
- Added an "About" dialog and button.
- Added many new readme sections.
- Added this changelog.

#### Changed

- Created a new user interface with modern technology.
- The emergency hotkey now also closes OverStim in addition to stopping the vibration.
- When the application is launched twice, it is now showing an error message instead of terminating the other process.
  This is less likely to cause instability or problems with antivirus.

#### Removed

- Auto-detecting the currently played hero is temporarily not available due to open problems.

#### Fixed

- Fixed the detection of Mercy's resurrect when using a controller or when the Flash Heal perk is equipped.
- Fixed the detections on UltraWide and other non-16:9 aspect ratio monitors. Be aware that the in-game aspect ratio in
  the video settings still needs to be set to 16:9 for all monitors.
- Fixed a crash when Intiface Central was closed while OverStim was running.
- OverStim can now be started before Intiface Central. The connection to Intiface Central is only established when the
  "Start" button is pressed.
- You can now select the GPU ID and monitor ID in the config file, in case you do not run Overwatch on the main
  GPU/monitor.
- When there is a problem with the config file, a helpful error message is displayed and OverStim is launching with
  default options instead. Before it was just silently crashing.

#### Internal

- Refactored the application from PySimpleGUI to Qt, added type hints, introduced new modules `main_window.py`,
  `controller.py`, and `vibe.py`.
- Added a build script `build_and_package.bat` for PyInstaller and Inno Setup.
- Added a version file `overstim\verstion.txt` for central version management.

## Second Generation - [cryo-es/OverStim](https://github.com/cryo-es/OverStim)

### 0.9.1 - 2024-11-23

- Add experimental ultrawide support (thank you pharmercy69 for contributing code for this)
- Add Juno to hero drop-down box (oops)

### 0.9.0 - 2024-07-20

- Added support for Juno!
- Slowly increasing vibration while using Glide Boost
- Slowly increasing vibration while using Pulsar Torpedoes, with a big buzz at the end while you fire them
- Just like all heroes, has optional vibration for eliminations, assists, saves, receiving Mercy beams, receiving Zen
  harmony orb
- Automatic hero detection

### 0.8.1 - 2024-04-23

- Massive performance improvements due to detection optimizations and a new screenshot system, OverStim is now more than
  2x faster
- Fixed broken detections caused by undocumented Overwatch UI tweaks

### 0.8.0 - 2024-01-22

- Added support for Lúcio: 15% vibe when using healing song, 30% when using speed song. Can be replaced with a custom
  pattern via config, will likely be replaced with a preset pattern in future.
- Consistency and performance improvements for automatic hero detection. It used to be unreliable, but now it's in a
  really good place.
- A large refactor of how hero-specific features are implemented, making it tidier and easier to add new heroes and
  features in the future. :)
- I decided to stop marking the GitHub releases as pre-releases, although I still consider OverStim to be in "beta"
  until we reach v1.0.0.

### 0.7.2 - 2024-01-20

- Fixed all broken detections (some things had broken over the last 9 months as the OW devs made UI changes)
- Improved reliability of automatic hero detection

### 0.7.1 - 2023-04-10

- Fixed broken detections caused by an Overwatch update slightly moving many UI elements

### 0.7.0 - 2023-02-23

- Added a configurable emergency stop key combination (CTRL-SHIFT-WINDOWS by default).
- Added automatic hero detection for Baptiste, Brigitte, Kiriko, and Lúcio.
- Added support for patterns (a major reason that this release took so long. This allows cool stuff in the future).
- Changed Sombra's hack mode 2 to use a set pattern (for now).
- Fixed an issue causing OverStim to only control one vibrator per device.
- Fixed an issue preventing multiple simultaneous resurrect vibes.

### 0.6.0 - 2023-02-10

- Fixed the following issues, which were caused by UI changes in OW2's Season 3 update:
    - No detection of Mercy's heal beam
    - No detection of Mercy's damage beam
    - No automatic hero detection for Zenyatta
- While fixing the above issues, also improved detection of all three things compared to their previous non-broken
  state.

### 0.6.0 - 2023-02-07

- Added feature: being hacked by Sombra disables your vibrator (or, optionally, makes it go wild)

### 0.5.4 - 2023-02-05

- Fixed a bug that was preventing detection of Mercy's damage beam

### 0.5.3 - 2023-02-05

- Fixed a bug that would immediately revert manual hero selections
- Fixed a bug that would cause a crash when you got orbed by a friendly Zenyatta
- Fixed an issue where there could occasionally be multiple instances of OverStim running
- Minor optimization of automatic hero detection

### 0.5.2 - 2023-02-04

- Fixed a critical error that would occur when the player died
- Fixed automatic hero detection causing switches to "Other" when it shouldn't
- Fixed stuck vibes when hero switches occurred while some hero-specific vibes were active
- Fixed default MAX_VIBE_INTENSITY

### 0.5.1 - 2023-02-04

- Fixed a critical error that would occur on launch

### 0.5.0 - 2023-02-04

- Added automatic detection of screen resolution
- Added a checkbox to disable automatic hero detection
- Added support for automatically switching hero back to "Other" if no supported hero has been detected recently
- Prevented window from closing if an unknown error occurs
- Made config more organised and easier to understand

### 0.4.0 - 2023-02-02

- Added optional, disabled by default feature: vibrate while being harmony orbed by Zenyatta (+30% intensity while
  active)
- Added automatic detection of switching to heroes that have hero-specific features (does not detect switching from
  those heroes to an unsupported hero though)
- Fixed a bug where after stopping and starting OverStim, the minimum intensity would be stuck at whatever your
  intensity when you pressed stop
- Changed the "updated intensity" message to include the type of event causing the change
- Added extra config note for features that are triggered by other players

### 0.3.0 - 2023-02-02

- Added config option to limit maximum vibration intensity
- Removed MIN_INTENSITY_STEP from config, OverStim now handles this automatically
- Fixed a bug which could cause stuck vibrations when switching heroes while a hero-specific vibration effect was active
- Made it clearer which config values can be non-integers

### 0.2.0 - 2023-02-01

- Added hero-specific features for Zenyatta (+15% for harmony orb, +20% for discord)
- Fixed a bug introduced in v0.1.3 which caused a stuck vibe after resurrect
- Changed default of MERCY_BEAM_DISCONNECT_BUFFER from 9 to 11 in the config

### 0.1.3 - 2023-02-01

- Fixed an exploit that allowed players to trigger the vibe reward for an event multiple times by spamming tab to
  repeatedly obscure and reveal its visual trigger.

### 0.1.2 - 2023-01-31

- Fixed a bug that was causing death to prevent all detection and vibration until OverStim was restarted.

### 0.1.1 - 2023-01-31

- Updated READ_BEFORE_USING.txt with some more info.
- Added a message to the debug window reminding you to read READ_BEFORE_USING.txt.
- Included the license in the zipped release.

### 0.1.0 - 2023-01-30

- Rebranded to OverStim
- Moved to a new repository (this one!)
- Added a hero select dropdown box to the GUI, which enables hero-specific features (Mercy is the only hero with
  hero-specific features currently)
- Fixed an issue that could occur during killcam/death spectation where vibration could trigger and then get stuck
  until respawn
- Changed default "save" vibration intensity from 1 to 0.5
- Added support for detecting multiple simultaneous saves
- Added more explanatory comments in the config
- Changed USING_INTIFACE to True by default in the config
- Changed BEEP_ENABLED to False by default in the config
- Exposed the beam disconnect buffer size in the config, read the config comment above it for more info
- Exposed the option to disable continuous scanning for new devices in the config
- Added checks for invalid config settings
- Slightly improved event detection
- Made minor optimizations
- Made minor improvements to the GUI
- Migrated from the deprecated buttplug 0.3.0 to the community maintained buttplug-py

### 0.0.1 - 2023-01-30

- Previous versions of this project can be found at the
  [old repository](https://github.com/cryo-es/owcv_integration_demo/releases).

## First Generation - [cryo-es/owcv_integration_demo](https://github.com/cryo-es/owcv_integration_demo)

### 0.6.0 - 2023-01-30

- This project has rebranded to OverStim, and migrated to a
  [new repository](https://github.com/cryo-es/OverStim/releases). All future updates will be posted there.

### 0.5.1 - 2023-01-29

- Fixed a floating point arithmetic error that could cause vibration to get stuck at a fixed value or become negative.
- Exposed minimum intensity step in config. If your device can handle steps of 5% intensity, set it to 0.05. If it can
  only handle steps of 10%, set it to 0.1.
- Increased default assist vibration intensity from 0.1 to 0.15.
- Increased default damage beam vibration intensity from 0.2 to 0.3.
- Improved detection of Mercy's heal and damage beams.

### 0.5.0 - 2023-01-28

- Added program status and device count to GUI
- Exposed websocket address and port in config
- Stopped GUI from crashing on launch if Intiface isn't open
- Added more fail-safes preventing stuck vibration
- Reordered the config
- Minor optimizations

### 0.4.0 - 2023-01-28

- Added program status and device count to GUI
- Exposed websocket address and port in config
- Stopped GUI from crashing on launch if Intiface isn't open
- Added more fail-safes preventing stuck vibration
- Reordered the config
- Minor optimizations

### 0.3.2 - 2023-01-26

- Lowered default refresh rate to 10 refreshes/second.
- Fixed crash when handling disconnected devices.
- Fixed crash when quitting program in no-Intiface mode.

### 0.3.1 - 2023-01-26

- Lowered default refresh rate to 10 refreshes/second.
- Fixed crash when handling disconnected devices.
- Fixed crash when quitting program in no-Intiface mode.

### 0.3.0 - 2023-01-26

- Added support for resolutions other than 1920x1080.
- Added optional feature: vibrate when being beamed by Mercy.
- Re-enabled constant scanning for newly connected devices.

### 0.2.3 - 2023-01-25

- Improved performance by about 50%.
- Capped the rate at which it checks your screen (30 times/sec).
- Slightly improved detection accuracy.

### 0.2.2 - 2023-01-25

- Fixed yet another crash-shortly-after-launch bug
- Added some minor optimizations

### 0.2.0 - 2023-01-24

- Fixed an issue that was causing a near-immediate crash.

### 0.1.0 - 2023-01-24

- Initial release.
