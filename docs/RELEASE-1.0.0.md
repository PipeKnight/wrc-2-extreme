**Happy New Year!**

This is the first public version of my independent port of WRC II Extreme (Evolution Studios, 2002) for Windows, Linux and macOS. It builds the game on your computer from your own PlayStation 2 disc. It joins my ports of [WRC 3](https://github.com/PipeKnight/wrc-3), [WRC 4](https://github.com/PipeKnight/wrc-4) and [WRC: Rally Evolved](https://github.com/PipeKnight/wrc-rally-evolved). Thank you to the player who tried it before it was finished and told me what was wrong!

### Start here

You need an image of your own disc as an `.iso` file: the European disc `SCES-50934`. The Japanese disc `SLPM-65284` is refused for now, because I have no copy to try. If you have one, please tell me.

- **Windows x64:** [download the portable EXE](https://github.com/PipeKnight/wrc-2-extreme/releases/download/v1.0.0/WRC2Extreme-Windows-x64.exe), run it, choose the disc image and then a folder for the game. The Easy Setup ZIP contains the same EXE and the RecompLauncher profile.
- **Linux x64:** run the [AppImage](https://github.com/PipeKnight/wrc-2-extreme/releases/download/v1.0.0/WRC2Extreme-Linux-x64.AppImage), or extract the tarball and run `WRC2Extreme/AppRun`.
- **Apple Silicon, macOS 15+:** open the DMG and copy WRC2Extreme to Applications. The app is signed ad hoc, without Apple's notarization.

Windows downloads its build tools on first use, about 320 MB, and so does Linux if the system lacks them; Linux needs Python 3.10+ and curl. On a Mac, install Xcode's command line tools and run `brew install python cmake ninja sdl2` first. Python must be 3.10 or newer: with Apple's own Python 3.9 the setup stops near its end. The first start builds the game on your computer. That took between 17 and 39 minutes on a test machine with slow cores that was busy with other work. Later starts go straight to the game.

### What you get

- **Picture format:** 4:3, 16:9 stretched, or a **wide race camera** that shows more of the road at the sides while the speedometer and the other displays keep their shape. Choose it in F1 or in the start window on Windows.
- **Resolution** up to 4x, full screen, VSync and less input lag.
- **Quick saves,** keys you can change, and a layout with the throttle and brake on analog triggers.
- **Everything in one folder.** On Windows you choose it, and the game takes about 0.5 GB there after the setup. Deleting the folder removes the game.

### Driving

| | Keyboard | Controller |
| --- | --- | --- |
| Throttle, brake | Up and Down, or W and S | Cross and Square, or the right stick |
| Steer | Left and Right, or A and D | Left stick or D-pad |
| Handbrake | Space | Circle or R2 |
| Gear down, gear up (automatic at first: Options, Global Control) | Q, E | L1, R1 |
| Change view | C | Triangle |
| Pause | Esc | Start |
| Menu of this program: picture, quick saves, keys, quit | F1 | Hold Select, then press Start |

In the menus, Enter chooses and C or Backspace goes back. Cross and Square are switches in this game; the right stick is a real pedal. `--controls racing-triggers` puts throttle and brake on the analog triggers, `--controls wheel` is for a wheel with pedals. If the game is slow, choose 1x under F1, or start with `--scale low-spec`.

**Saving:** the game asks whether it may format a new memory card, and NO is chosen first. Press left for YES, otherwise nothing is saved.

### What I tested

I tested with programs that press the buttons, on Linux. **I have not played it by hand.**

- **Driving:** four whole stages from the start to the results: Cyprus on gravel, Monaco on asphalt, Sweden on snow at night, and New Zealand in the rain. The split times add up, and the pictures looked at were right. New Zealand was driven again with the finished Linux package; the others with earlier builds.
- **Modes:** each one was started and driven for 20 to 35 seconds, from Quick Race to Custom Championship, and split screen with two virtual controllers.
- **The finished Linux package:** the whole setup from the real disc into an empty folder took 29 minutes on a busy server. Every choice of the launcher and the start window except Direct3D 12 was started there. In its window I tried quick saves, the F1 menu, the picture formats, full screen and closing. All this was drawn without a graphics card, so it says nothing about speed.
- **Saving:** a championship after its first rally and a replay, both loaded again after a restart, also with the finished package.
- **Windows:** the finished EXE set the game up from the real disc under Wine on Linux and drove for half a minute there. On a real Windows only GitHub's check ran: start window, folder, download of the build tools, and a made-up program in a window with Direct3D 12. **The game itself has not run on my Windows yet.**

### Known limits

- Let the first start finish: closed or cut off during the setup, the next start translates the game and prepares its vector programs again from the beginning.
- **Speed on Windows is not measured.** The game needs 50 pictures a second. On Linux, two slow processor cores and a strong NVIDIA card reached 95 at 1x and 80 at 2x in falling snow. A player with Windows found it slow at 2x in heavy snow, and I don't know why yet.
- **Helper threads** (start window, `--helper-threads on`) are new on Windows and off at first. With four cores or more they may make the game faster at 2x and higher. With two cores leave them off.
- Not tried: the whole setup and the game on a Mac or a Steam Deck, AMD and Intel graphics cards, real controllers and wheels, sound and films by ear and eye.
- Not played: a whole rally or championship to its end, languages other than English.
- If the sound is distorted, set "Mix headroom" in F1 to 6 dB. The game mixes very loudly.
- The game turns the wheels less at high speed. That is its own rule.

If something is wrong, please [open an issue](https://github.com/PipeKnight/wrc-2-extreme/issues) with your system, your graphics card and the newest file from the `logs` folder whose name starts with the date. Please check it for personal paths first, and do not post disc data.

### Credits

The port is built on [ps2-native-recomp](https://github.com/exoteric33/ps2-native-recomp) by exoteric33, Samir Nuri and others (MIT). The findings of [WRC-Recomp](https://github.com/ADHD-TISM/WRC-Recomp) about the first game helped me to understand this one; none of its code is in here. The button layouts come from [SDL_GameControllerDB](https://github.com/mdqinc/SDL_GameControllerDB) (zlib). [All credits and licences](https://github.com/PipeKnight/wrc-2-extreme/blob/v1.0.0/README.md#credits).

The icon is the game's official cover art. It belongs to its owners and is not covered by the MIT licence.

I use AI coding tools to help implement and test the port.

[Setup and controls](https://github.com/PipeKnight/wrc-2-extreme/blob/v1.0.0/README.md) · [Tested routes](https://github.com/PipeKnight/wrc-2-extreme/blob/v1.0.0/docs/STATUS.md) · [Checks and limitations](https://github.com/PipeKnight/wrc-2-extreme/blob/v1.0.0/docs/ACCEPTANCE.md)
