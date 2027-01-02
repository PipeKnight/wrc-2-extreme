# WRC II Extreme Recomp

An independent port of WRC II Extreme (Evolution Studios, 2002) for PlayStation 2, in Japan WRCⅡ EXTREME. It compiles the game on your computer from your own disc and runs it in a window on Windows, Linux and macOS, like my
[WRC 3](https://github.com/PipeKnight/wrc-3) and [WRC 4](https://github.com/PipeKnight/wrc-4).

Files are on the [Releases](https://github.com/PipeKnight/wrc-2-extreme/releases) page. **I have not played the port by hand yet;** the table below says what was tested and how.

No game data is included, and none will be. You need an image of your own disc (`.iso`).

## What works, and what nobody has tested

Everything was tested with programs that press the buttons, on Linux and without a screen.

| | |
| --- | --- |
| Seen working | Four whole stages to the results: asphalt, gravel, snow at night, rain. Every mode started, split screen with two virtual controllers. A championship and a replay saved and loaded after a restart |
| Setup | On Linux from the package with the real disc; the Windows EXE the same under Wine |
| Speed | The game needs 50 pictures a second. Two slow cores (E-cores of an i5-13500) with a strong NVIDIA card and Vulkan reached 95 at 1x and 80 at 2x in falling snow, when nothing else ran ([figures](docs/STATUS.md)). **Not measured on Windows;** a player found it slow at 2x in heavy snow there |
| On a real Windows | only GitHub's check, with a made-up program in a window on Direct3D 12 |
| Not tested | the game on a Mac or a Steam Deck, AMD and Intel graphics cards, real controllers and wheels, sound by ear |
| Not played | a whole rally or championship to its end, languages other than English |

[Status](docs/STATUS.md) names the evidence, [acceptance](docs/ACCEPTANCE.md) what is open.

## Download and play

| System | File | Needed first |
| --- | --- | --- |
| Windows x64 | `WRC2Extreme-Windows-x64.exe`, or `WRC2Extreme-Easy-Setup-Windows-x64.zip` for RecompLauncher | nothing; the first start downloads the build tools |
| Linux x64 | `WRC2Extreme-Linux-x64.AppImage` or `.tar.gz` | Python 3.10+ and curl; the first start downloads the build tools if the system lacks them |
| macOS 15 or later, Apple Silicon | `WRC2Extreme-macOS-arm64.dmg`, or the `.zip` for RecompLauncher | Xcode's command line tools and `brew install python cmake ninja sdl2`. Python must be 3.10 or newer; the one from Apple's tools is 3.9, and with it version 1.0.0 stops near the end of the setup |

The game needs a graphics card with Direct3D 12 or Vulkan (on a Mac: Metal). Without one it starts, but the processor has to draw the picture, and that is usually too slow to play.

Start it and choose your disc image. The first start builds the game, which took between 17 and 39 minutes on a test machine with slow cores that was busy with other work. Later starts go straight to the game. If something fails, the newest file in the folder `logs` says why.

| Keys | In a race | In the menus |
| --- | --- | --- |
| Arrow keys or W A S D | Throttle, brake, steering | Move |
| Space | Handbrake | |
| Q, E | Gear down, gear up (gears are automatic at first) | |
| C or Backspace | Change view | Back |
| Enter | Throttle | Choose |
| Esc or P | Pause and go on | |
| F1 | Menu of this program: quick saves, picture, resolution, keys, quit | the same |

Controllers work as on the PlayStation 2. Cross and Square are switches in this game, the right stick is a real pedal. `--controls racing-triggers` puts throttle and brake on the analog triggers, `--controls wheel` is for a wheel with pedals. `--scale 1` or `--scale low-spec` helps slow computers. `--help` lists every option.

## Discs

| Disc | Edition | State |
| --- | --- | --- |
| `SCES-50934` 1.00 | Europe, original and Platinum | accepted by its serial; runs |
| `SLPM-65284` 1.02 | Japan, WRCⅡ EXTREME by Spike. The reissue "Spike the Best" (`SLPM-65573` on the case) is the same disc and calls itself `SLPM-65284` | known from public lists; the setup names it and refuses it for now |
| `SCES-50935` | probably no edition of its own, see [findings](docs/FINDINGS.md) | the same |
| `SCED-51304`, `SCED-51305`, `SCED-51632` | demos | the same |

The setup looks at the serial, not at sums. An image whose sums are unknown is accepted, and the log then says which disc it was: serial, boot
program, version, volume name and sums.

```sh
python3 -B tools/disc.py IMAGE    # describe an image and say whether the setup would take it
python3 -B -m unittest discover -s tests
```

## Where the files go

**The data folder** holds everything of the game: memory card, keys, quick saves, logs, the build tools and the compiled game. Deleting it removes the game. The program says at the start where it is.

- **Windows:** a window asks for the disc image and a few settings; switched off, it comes back with `--settings` or Ctrl held at the start. The first start also asks for the folder, shows the free space of the drive and suggests `WRC2ExtremeRecomp` beside the program. To move it, hold Shift while you start the
  program, or start it with `--move`. A small file `WRC2ExtremeRecomp.txt` in `%LOCALAPPDATA%` only notes the folder, so that a newer program finds it. `--where` lists where everything is.
- **Linux:** `~/.local/share/WRC2ExtremeRecomp`. **macOS:** `~/Library/Application Support/WRC2ExtremeRecomp`. `WRC2_EXTREME_DATA` or `--data-dir` names another folder.
- **RecompLauncher** keeps it in `recompdata` inside the game's folder.

When the game is ready, the setup deletes what only it needed. The compiler stays, because the game compiles code that turns up late.

## Picture

F1, or Select and Start together, opens the menu. **Display settings** there has full screen, the window size, VSync, less input lag and a line with the pictures a second. The choices are kept in `keys.ini`.
What the start sets, such as `--vsync` or `--size`, wins over them.

On Windows the start window has full screen, the resolution, VSync, the kind of controls, the graphics interface and the helper threads. "As set in the F1 menu" leaves a choice to the game's own menu.

**Helper threads** (start window, RecompLauncher, or `--helper-threads on`): two more threads share the work of drawing. On Linux they are on unless you choose `off`. On Windows they are new and off at first: with four processor cores or more they may
make the game faster at 2x and higher, and they take about 250 MB more memory. With two cores leave them off: there they gain nothing. If the picture stops or looks wrong with them, switch them off again and tell me.

**Picture format** (F1, Display settings, or the start window): **4:3** is the picture as the game has it. **16:9, stretched** pulls the whole picture wide. With the **wide race camera** a race fills a window or screen that is wider than 4:3, up to 32:9, and shows more of the road. The speedometer and the other displays keep their shape and stand nearer to the middle; the menus and the service area stay 4:3.

## Saving

The game asks whether it may format a new memory card, and the answer NO is chosen first. Press left for YES, otherwise nothing is saved. It saves a championship after a rally, under "Save & continue", with a name of at least one letter.

The game's own 16:9 picture is in its options under visual. This port follows the choice with the shape of its window.

## Documents

- [What has to be found again](docs/FIND-AGAIN.md) for this game, and in what order
- [Findings of others](docs/FINDINGS.md) about this game and its sister games, with licences
- [Acceptance](docs/ACCEPTANCE.md): what was checked for a release and what is open

Images, the boot program, generated code, saves and captures stay under `local/`, outside Git.

## Credits

- [ps2-native-recomp](https://github.com/exoteric33/ps2-native-recomp) by exoteric33, Samir Nuri and others (MIT up to 17 December 2026): the
  translator and the runtime, at the revision pinned in `tools/backend.py`. The `upstream-*.patch` files bring later MIT commits by ripsnort, exoteric33,
  Stilgear and AsuraSerph to it; each names its commits. The other patches are shared with my other PS2 ports.
- [SDL_GameControllerDB](https://github.com/mdqinc/SDL_GameControllerDB) at commit `70f82c2cf9390c3f0add552eb36b60d360c4f91d`, unchanged: the button
  layouts of controllers that SDL itself does not know, under the [zlib licence](third_party/gamecontrollerdb/LICENSE).
- [WRC-Recomp](https://github.com/ADHD-TISM/WRC-Recomp) (MIT), a recompilation of the first WRC, and the other projects in [docs/FINDINGS.md](docs/FINDINGS.md) for what they found out. No code of theirs is in here.
- The player setup, the packaging, `tools/vectors.py` and most of `patches/` come from my other PS2 ports, first of all WRC 3 and [WRC: World Rally Championship](https://github.com/PipeKnight/wrc-1); the refusal of a second start comes
  from TOCA Race Driver and Battle Gear 3, the page "Display settings" from Battle Gear 3, the choice of the folder and the clean-up after the setup from The Fast and the Furious, by way of
  WRC 3, and the checks of the launcher profile and of the AppImage from Rumble Racing.

The setup downloads the rest to the player's computer; none of it is in this repository, and each part keeps its own licence: wgpu-native, SDL2 and on Windows the DirectX shader
compiler; as build tools on Windows llvm-mingw, CMake, Ninja and Python, on Linux systems without any the packages listed in `tools/linux-sdk.explicit` from
[conda-forge](https://conda-forge.org), installed with [micromamba](https://github.com/mamba-org/mamba). The AppImage starts with the MIT-licensed
[runtime of the AppImage project](https://github.com/AppImage/type2-runtime).

The icon is the game's official cover. It belongs to its owners and is not covered by the MIT licence ([details](packaging/ICON.md)).
