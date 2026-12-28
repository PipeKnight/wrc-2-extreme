# WRC II Extreme — status

## 2026-12-28 · Skeleton, without a disc

**Nothing of the game has run.** No image was here. Nothing below says anything about how the game behaves.

- **Structure** from my WRC 3 port at `4415305` (after its version 1.0.0). Left out: its documents, routes, recordings, capture sums, timing scenes, its icon and
  the sum of its first vector unit block. The 144 patches in `patches/order.txt` are its list, unchanged; three more files lie in the folder and are not applied.
- **Disc check** (`tools/disc.py`, `tools/game.py`, `tools/disc_report.py`; the last one comes unchanged from my Wangan Midnight port, `c242b92`). It accepts
  `SCES-50934` by its serial. The sums of the program and of the image are only written to the log: Wangan Midnight 1.0.0 refused original discs because
  their program had another sum than my copy. The log compares the image with the published one: 4,175,036,416 bytes, SHA-1
  `710393806b842f88ab9391ab35b163e821513b46`, MD5 `40dc3d64a7c89a075b0e26bf0a1eb40e`, CRC-32 `e71cedb7` ([redump.org/disc/4577](http://redump.org/disc/4577/), read on 28 December 2026).
  An image that ends before its files do is named as incomplete.
- **Checked:** on Linux, 32 unit tests with made-up images, one of them skipped because there is no icon yet. They cover: the European serial is accepted with
  unknown sums; other games, the Japanese editions and demos are refused by name; the log holds serial, boot program, version, volume name and sums and no path; a
  published image and an incomplete one are named. The patch list applies to the pinned runtime's source.
- **Other discs of the game:** `SCES-50935`, the Japanese edition and the demos are refused by name, and the log recognises the published images of the last two. One line in
  `tools/game.py` allows an edition once a copy was tried; a unit test then names each further place that needs its serial.
- **Not checked:** a real disc, a build of the runner in this repository, packages, Windows, macOS, RecompLauncher.

**Taken over and still to be proven here.** `recomplauncher.json`, `packaging/` and the workflow are WRC 3's with this game's name. They are a draft, not a claim. `tools/package.py`
stops until `packaging/` has the icon (`icon.png`, `icon.ico`, `icon.icns` and `ICON.md`, the official European cover), and the workflow starts only by hand.
The setup in `tools/desktop.py` expects a packed boot program, as in WRC 3; whether this game has one is the first question of [FIND-AGAIN](FIND-AGAIN.md).

**Next.** With the image: compare its sums, then steps 1 to 5 of [FIND-AGAIN](FIND-AGAIN.md).
