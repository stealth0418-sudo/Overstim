% OverStim

OverStim is a software tool that syncs your vibrator or sex toy with gameplay events in the game Overwatch 2, using 
screen recording and computer vision. It interfaces with the hardware through
[buttplug-py](https://github.com/Siege-Wizard/buttplug-py) and [Intiface Central](https://intiface.com/central/) from
the [Buttplug](https://buttplug.io/) project.

OverStim is a hobby project that is released completely free of charge under the copyleft AGPL license. It was
originally created and maintained by [cryo-es](https://github.com/cryo-es/OverStim). As of May 2025, the development and
maintenance have been taken over by me, Pharmercy69.

![](screenshot.png)

## Features

There are three vibration responses to choose from: a constant vibration value, a vibration pattern, or a punishing
silence that disables all vibration. Each trigger can be customized or disabled individually. Some triggers are only
available to specific heroes while the generic triggers work with all heroes.

| Hero     | Trigger               | Vibe    | Duration |
|----------|-----------------------|---------|----------|
| Mercy    | Resurrect             | 100%    | 4 secs   |
| Mercy    | Heal Beam             | 10%     |          |
| Mercy    | Damage Beam           | 30%     |          |
| Juno     | Glide Boost           | Pattern | 1 loops  |
| Juno     | Pulsar Torpedoes Lock | Pattern |          |
| Juno     | Pulsar Torpedoes Fire | 100%    | 1.3 secs |
| Lucio    | Healing Song          | 15%     |          |
| Lucio    | Speed Song            | 30%     |          |
| Zenyatta | Harmony Orb           | 15%     |          |
| Zenyatta | Discord Orb           | 20%     |          |
| All      | Elimination           | 30%     | 6 secs   |
| All      | Assist                | 15%     | 3 secs   |
| All      | Save                  | 50%     | 4 secs   |
| All      | Hacked By Sombra      | Silence |          |
| All      | Beamed By Mercy       | 30%     |          |
| All      | Orbed By Zenyatta     | 30%     |          |

## License

![](agplv3-with-text-162x68.png)

This program is free software: you can redistribute it and/or modify it under the terms of the
[GNU Affero General Public License](https://www.gnu.org/licenses/agpl.html) as published by the Free Software
Foundation, either version 3 of the License, or (at your option) any later version.

This program is distributed in the hope that it will be useful, but WITHOUT ANY WARRANTY; without even the implied
warranty of MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the GNU Affero General Public License for more
details.
