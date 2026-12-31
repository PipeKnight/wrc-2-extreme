# 0.1.0 (draft, not released)

The first version of my port of WRC II Extreme (2002) for Windows, Linux and macOS. It builds the game on your computer from your own PlayStation 2 disc.

### Start here

You need an image of your own disc as an `.iso` file: the European disc `SCES-50934`. The Japanese disc `SLPM-65284` is refused for now, because I have no copy to try.

- **Windows x64:** download `WRC2Extreme-Windows-x64.exe`, run it and choose a folder and the disc image. The Easy Setup ZIP contains the same EXE and the RecompLauncher profile.
- **Linux x64:** run `WRC2Extreme-Linux-x64.AppImage`, or extract the tarball and run `WRC2Extreme/AppRun`.
- **Apple Silicon, macOS 15+:** open the DMG and copy WRC2Extreme to Applications. The app is signed ad hoc, without Apple's notarization.

The first start builds the game and shows how far it is. That took 17 minutes on a Linux test machine that was busy with other work; Windows and Linux systems without build tools download them first. Later starts go straight to the game.

### Driving

| | Keyboard | Controller |
| --- | --- | --- |
| Throttle, brake | Up and Down, or W and S | Cross and Square, or the right stick |
| Steer | Left and Right, or A and D | Left stick or D-pad |
| Handbrake | see F1, "Keys" | Circle or R2 |
| Pause | see F1, "Keys" | Start |
| Menu of this program: picture, quick saves, keys, quit | F1 | Hold Select, then press Start |

Cross and Square are switches in this game, only the right stick is a real pedal. `--controls racing-triggers` puts throttle and brake on analog triggers, `--controls wheel` is for a wheel with pedals.

**Saving:** the game asks whether it may format a new memory card, and NO is chosen first. Press left for YES, otherwise nothing is saved.

### Good to know

- If the sound is distorted, set "Mix headroom" in F1 to 6 dB. The game mixes very loudly.
- The game's own 16:9 picture is in its options under visual. The window follows it.
- The game turns the wheels less at high speed. That is its own rule.

### Known limits

- Not tried: a real Windows PC, a Mac, a Steam Deck, AMD and Intel graphics cards, a real controller or wheel, and a person playing it for long.

If something is wrong, please [open an issue](https://github.com/PipeKnight/wrc-2-extreme/issues) with your system, your graphics card and the newest file from the `logs` folder. Please do not post disc data.

The icon is the game's official cover art. It belongs to its owners and is not covered by the MIT licence.

I use AI coding tools to help implement and test the port.
