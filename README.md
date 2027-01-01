# WRC II Extreme Recomp

The beginning of an independent port of WRC II Extreme (Evolution Studios, 2002) for PlayStation 2, in Japan WRCⅡ EXTREME. The goal is a port like my
[WRC 3](https://github.com/PipeKnight/wrc-3) and [WRC 4](https://github.com/PipeKnight/wrc-4) for Windows, Linux and macOS: it compiles the game on your computer from your own disc.

**There is nothing to download yet.** The European disc runs on Linux from power-on through whole stages to the results, driven by my test driver: on asphalt and gravel, on snow at night and in the rain. A championship is saved on the
memory card and goes on after a restart.

- **Setup for players:** builds the game on Linux from the disc and deletes afterwards what only it needed; the compiled game takes about 50 MB. With a made-up disc it was killed at every step: nothing kept running, and the next start went on.
- **Packages** for Windows, Linux and macOS are built and checked by GitHub without the game.
- **Speed:** two slow processor cores and a graphics card reached 55 pictures a second and more at 1x in the three places tried, when nothing else ran on them; the game needs 50 ([figures](docs/STATUS.md)).
- **Not tried yet:** the game itself on Windows and macOS, a real controller or wheel, listening to the sound, a person at the controller.

[Status](docs/STATUS.md) says what was checked.

No game data is included, and none will be.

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
- [Acceptance](docs/ACCEPTANCE.md): everything a release needs. All of it is open

Images, the boot program, generated code, saves and captures stay under `local/`, outside Git.

## Credits

- [ps2-native-recomp](https://github.com/exoteric33/ps2-native-recomp) by exoteric33, Samir Nuri and others (MIT up to 17 December 2026): the
  translator and the runtime, at the revision pinned in `tools/backend.py`. The `upstream-*.patch` files bring later MIT commits by ripsnort, exoteric33,
  Stilgear and AsuraSerph to it; each names its commits. The other patches are shared with my other PS2 ports.
- [SDL_GameControllerDB](https://github.com/mdqinc/SDL_GameControllerDB) at commit `70f82c2cf9390c3f0add552eb36b60d360c4f91d`, unchanged: the button
  layouts of controllers that SDL itself does not know, under the [zlib licence](third_party/gamecontrollerdb/LICENSE).
- The projects in [docs/FINDINGS.md](docs/FINDINGS.md) for what they found out. No code of theirs is in here.
- The player setup, the packaging, `tools/vectors.py` and most of `patches/` come from my other PS2 ports, first of all WRC 3 and [WRC: World Rally Championship](https://github.com/PipeKnight/wrc-1); the refusal of a second start comes
  from TOCA Race Driver and Battle Gear 3, the page "Display settings" from Battle Gear 3, the choice of the folder and the clean-up after the setup from The Fast and the Furious, by way of
  WRC 3, and the checks of the launcher profile and of the AppImage from Rumble Racing.

The setup downloads the rest to the player's computer; none of it is in this repository, and each part keeps its own licence: wgpu-native, SDL2 and on Windows the DirectX shader
compiler; as build tools on Windows llvm-mingw, CMake, Ninja and Python, on Linux systems without any the packages listed in `tools/linux-sdk.explicit` from
[conda-forge](https://conda-forge.org), installed with [micromamba](https://github.com/mamba-org/mamba). The AppImage starts with the MIT-licensed
[runtime of the AppImage project](https://github.com/AppImage/type2-runtime).

The icon is the game's official cover. It belongs to its owners and is not covered by the MIT licence ([details](packaging/ICON.md)).
