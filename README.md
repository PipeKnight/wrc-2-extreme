# WRC II Extreme Recomp

The beginning of an independent port of WRC II Extreme (Evolution Studios, 2002) for PlayStation 2. The goal is a port like my
[WRC 3](https://github.com/PipeKnight/wrc-3) and [WRC 4](https://github.com/PipeKnight/wrc-4): it compiles the game on your computer from your own disc.

**Nothing has run yet, and there is nothing to download.** I had no image of the disc when I wrote this. What is here is the common structure of my
WRC 3 port, the check of the disc, and notes about what has to be found out for this game. [Status](docs/STATUS.md) says what was checked.

No game data is included, and none will be.

## Discs

| Disc | Edition | State |
| --- | --- | --- |
| `SCES-50934` 1.00 | Europe, original and Platinum | the target; not tried yet |
| `SLPM-65284` 1.02 | Japan, WRCⅡ EXTREME by Spike. The reissue "Spike the Best" (`SLPM-65573` on the case) is the same disc and calls itself `SLPM-65284` | known from public lists; the setup names it and refuses it for now |
| `SCES-50935` | probably no edition of its own, see [findings](docs/FINDINGS.md) | the same |
| `SCED-51304`, `SCED-51305`, `SCED-51632` | demos | the same |

The setup looks at the serial, not at sums. An image whose sums are unknown is accepted, and the log then says which disc it was: serial, boot
program, version, volume name and sums.

```sh
python3 -B tools/disc.py IMAGE    # describe an image and say whether the setup would take it
python3 -B -m unittest discover -s tests
```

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
