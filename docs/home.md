% OverStim

OverStim is a software tool that syncs your vibrator or sex toy with gameplay events in the game Overwatch 2, using
screen recording and computer vision. It interfaces with the hardware through
[Intiface® Central](https://intiface.com/central/) from the [Buttplug](https://buttplug.io/) project and the
[buttplug-py](https://github.com/Siege-Wizard/buttplug-py) library.

This is a hobby project that is released completely free of charge under the copyleft
[AGPL](https://www.gnu.org/licenses/licenses.html) license. It was originally created and maintained by
[cryo-es](https://github.com/cryo-es/OverStim). As of May 2025, the development and maintenance have been taken over by
me, Pharmercy69.

The OverStim software and website are not affiliated with, endorsed by, or in any way officially connected with Blizzard
or Overwatch. Intiface is a registered trademark of Nonpolynomial Labs, LLC.

![](screenshot.png)

## Features

There are three vibration responses to choose from: a constant vibration value, a vibration pattern, or a punishing
silence that disables all vibration. Each trigger can be customized or disabled individually. Some triggers are only
available to specific heroes while the generic triggers work with all heroes.

| Hero     | Trigger               | Vibe    | Duration |
|----------|-----------------------|---------|----------|
| Mercy    | Heal Beam             | 10%     |          |
| Mercy    | Damage Beam           | 30%     |          |
| Mercy    | Resurrect             | 100%    | 4 secs   |
| Mercy    | Flash Heal            | 100%    | 0.5 secs |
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
| All      | Endorsement Received  | Pattern |          |
