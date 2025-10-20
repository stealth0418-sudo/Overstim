# OverStim - Getting started

1. Download and install [Intiface Central](https://intiface.com/central/).
2. Download and install [OverStim](3_download.md).
3. Read the notes below before starting anything.
4. Open Intiface Central.
5. In Intiface Central, click the big play button in the top left (Start Server).
6. Launch OverStim from your Windows start menu.
7. In OverStim, click "Start".
8. In OverStim, select the hero you're playing.

## Known issues

Check these known issues, to be sure you are aware of them before using the program:

- Only Windows is officially supported.
- The display mode in the Overwatch video settings must be set to fullscreen or borderless windowed.
- There must not be any black bars on your screen; so the aspect ratio in the Overwatch video settings must be set to
  that of your monitor. Special aspect rations like UltraWide are supported since version 2.2.
- For some triggers, the text language in the game settings of Overwatch in the Battle.net launcher must be set to
  English.
- Only the standard Unranked Quick Play mode is officially supported. Other modes may work as well, but there is no
  guarantee. Especially Stadium Powers that change ability cooldowns will cause detection problems (for example Mercy's
  Equivalent Exchange and Kiriko's Two-Zu).
- The Spectating trigger will not work when using a controller.
- Triggers will not work while the scoreboard or menu is open.
- It is normal to have some input lag when you are on the Windows desktop while OverStim is running. It should not
  affect performance in-game.

If some abilities are still not detected, please [report the problem](4_community.md).

## Intiface central

Every time you use OverStim, you must also launch Intiface Central and start the Intiface server by clicking the big
blue play button. This must be done before clicking the Start button in OverStim.

Have a look at the [Intiface Central website](https://intiface.com/central/) if you need help with it.

## Emergency keyboard shortcut

The emergency stop key combo is Ctrl-Shift-Windows. For most people, these are the three bottom-left keys on their
keyboard. If you panic, just smack that corner of your keyboard. **Please test the emergency stop to make sure it works
on your computer before relying on it.**

## Customizing the vibration

To customize the vibration for a trigger, double-click on the entry in the list. Here you can choose between a constant
vibration or a pattern, and change the intensity. You can also select a punishing silence that disables all vibration.
The checkboxes disable the corresponding triggers.

The pattern is a list of intensity and duration pairs and currently must be entered in a text field.  
Example: 20% 2.5s, 65% 1s, 5% 4s  
Equivalent short notation: 20 2.5, 65 1, 5 4

Finally, there are more advanced settings behind the "Settings" button at the top. The most important one is the **Max
Vibe Intensity**, in case your toy is too powerful and 100% intensity is too much. You can use this setting to limit
the maximum vibration intensity.

## Optimizing the performance

If you experience performance problems, you can try this:

- In the Settings menu, reduce the Max Refresh Rate value. The default is 25, you can try 15 or even less. If it is too
  low, it can cause missed triggers and delayed vibration.
- Reduce the number of active triggers by removing the checkmark in the Hero/Trigger table. To observe the real
  performance impact, go to the Settings and enable Show Debug Information. Here you can see the number of active
  templates that are checked in the image.

## Anticheat

To our best knowledge, OverStim will _not_ be falsely detected as cheat software by Blizzard. It does not hook into
memory or the game code. It does not modify game files. It does not automatically generate any input to the game. It
does not give you a competitive advantage. It only watches the screen (like Discord screenshare and OBS do) and uses
image recognition to detect what's happening in the game.

## Antivirus

Since OverStim is not used by that many people, it can trigger a warning by Windows Defender SmartScreen. This is
expected can be skipped by clicking "More Info" and then "Run Anyway".

There are no known cases of OverStim getting flagged as malware. If you experience this, it is recommended to
double-check with a developer or the community.

The source code is publicly available. If you are familiar with Python programming and want to know exactly what
OverStim does, feel free to [have a look inside](5_source_code.md).
