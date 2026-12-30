# What others found out

Searched on 28 December 2026: GitHub (repositories and code), the web, PCSX2's database and patch collection, Redump, psxdatacenter. **For WRC II Extreme itself I found no
recompilation, decompilation, file tool, 60 Hz patch or widescreen patch.** The sister games gave this. No code was taken from any of them.

| Source | Licence, state | Use here |
| --- | --- | --- |
| [ADHD-TISM/WRC-Recomp](https://github.com/ADHD-TISM/WRC-Recomp), a recompilation of the first game (`SLUS-20419`) | MIT (`LICENSE`), `6648824d58de`, 26 December 2026 | the closest relative: findings below. Code only from its autopilot (road search, stage clock), with credit: see below |
| [PCSX2](https://github.com/PCSX2/pcsx2) `GameIndex.yaml` | GPL-3.0, `770440a17e73` | findings only, no code and no patch |
| [PCSX2/pcsx2_patches](https://github.com/PCSX2/pcsx2_patches) | no licence named on 28 December 2026, `1b2f9080d45e` | has a file for the first game, none for WRC II, WRC 3, WRC 4 or Rally Evolved |
| [LumoZitrix/motorstorm-archive-tools](https://github.com/LumoZitrix/motorstorm-archive-tools) | MIT, `8ca2553af6ab`, 6 July 2026 | archives of the studio's later games; nothing for PS2 WRC games |
| [Redump 4577](http://redump.org/disc/4577/), [psxdatacenter](https://psxdatacenter.com/psx2/games2/SCES-50934.html) | facts | sums, serials, release dates, seven languages (English, French, German, Italian, Spanish, Portuguese, Finnish) |

## Which discs exist

Redump has five: Europe (4577), Japan (43787, version 1.02) and the demos 92316, 637 and 15364. Japan's two releases are one disc, whose own serial is `SLPM-65284`.

**`SCES-50935`** stands in PCSX2's list as "PAL-Unk" and in older serial lists, without languages or a cover. Redump has no such disc. The
[list of European discs that are not dumped](https://wiki.redump.info/Sony_PlayStation_2_-_PAL_Undumped_Discs) says about it, read on 28 December 2026: the existing dump has all
languages, and another game claims the number. So it is probably a mistake in lists or a number that was never used, not another set of languages. Nobody has shown a disc,
which does not prove that there is none; the setup names it if one turns up.

## Early builds

[Hidden Palace](https://hiddenpalace.org/WRC_II:_Extreme_(Sep_2,_2002_prototype)) describes two builds from before the release, of 23 July and 2 September 2002. By its pages, Select during a stage opens a debug menu
in both: end the race, damage, jump to checkpoints, in July also straight to each checkpoint. Both are said to need the workaround for late vector kicks. The pages say nothing about function names.
The July build was looked at on 28 December 2026, for study only. It starts as `SCES_501.39`, the serial of the first WRC, so the setup refuses it by name. Its boot program is not packed and
still has function names and debug data, which the released one has not. Neither they nor anything else from it is in this repository. The September build has the released
serial, version, file names and even the same `SYSTEM.CNF`; its volume has no name and is dated 30 August 2002. Only its boot program tells it apart, so the setup refuses exactly that program by its sum. It is not packed
either and has 4,187 returns, but no names. The Windows program looks at the serial only, so there the setup step after it refuses the disc. **To check in the released program:** whether code of that menu is still there. It would shorten test drives. Nothing from an early build goes into this repository.

## PCSX2 about WRC II Extreme

The entry for `SCES-50934` calls the game playable. It and those of the Japanese discs list three things: the workaround for late vector kicks, without which polygons are torn, and
two settings for the depth-of-field blur at higher resolutions. The four other WRC games need the kick workaround as well; WRC 3, WRC 4 and Rally Evolved run here with
`PS2_VU_DEFER_XGKICK=1`. Settings that other WRC games have and this one does not: sun and shadow flushes (WRC 3, WRC 4, Rally Evolved), other rounding (WRC 1, WRC 4), a branch in a delay slot
(WRC 3, Rally Evolved), a moved unpacker (WRC 4). An absent setting may also mean that nobody looked.

## The first game, from WRC-Recomp's notes

Everything here is about `SLUS-20419` and has to be checked on this disc. Addresses are left out, because they belong to that program.

- **Program.** Not packed: one segment from `0x100000`, no section names. The constructors of static objects lie behind the data, and only a table points to them (23 entries). One block of
  code is linked for other addresses and must not be translated in place.
- **Disc.** `WRC/DATA/DVD.DAT` is one archive of 2.8 GB and `DVD.BIN` its table; Rally Evolved has the same pair. The studio's own driver `EVO_OPT4.IRX` reads it and plays sound. `LGDEV.IRX` is for Logitech wheels.
- **Origin of its hardware models.** They were copied from the author's earlier projects and compared with PCSX2 (GPL). My port of the first WRC read them and found no copied text, but did not compare
  them with PCSX2's source, so where they come from is open. I take findings from them and no code.
- **Kicks.** Vector programs kick first and store the rest of the packet after it: one the fourth corner one pair later, another six of nine quadwords, one every two pairs. A
  rule that waits for one store only does not cover the second form.
- **Clipping.** A program reads the result of a division after `WAITP`, relying on the time that this wait takes, and reads flags exactly four pairs after they are set. A runtime without both draws wedges near the camera. Mine has code for both; whether that is enough here is open.
- **Sun.** The game reads a row of the depth buffer back for the sun's flare each picture. That stalls a graphics card.
- **Sound.** The sum of the voices passes full scale at the start of a stage; a 32-bit product with the master volume then wrapped and crackled. Mine multiplies in 64 bits (`sound-headroom`).
- **16:9** is an option of the game, squeezed into the 4:3 picture. The camera takes an aspect of 4/3 or 16/9. WRC 3 and later keep height / width instead (0.75 or 0.5625).
- **Archive.** WRC-Recomp describes `DVD.DAT` but has no reader for it.
- **Driving by program.** The road is a table of 8 to 64 lines along the stage, not the one path with a descriptor that WRC 3 has. Fixed pointers did not work on every stage; a search by form did.
  The stage clock lies in the car's data and counts pictures.
- **Controls.** Cross is the throttle and Square the brake and reverse gear. Both are switches in the usual setup: every pressure from 1 to 255 does the same. By the game's own page the right stick accelerates and brakes too.
