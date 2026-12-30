# What has to be found again

Compared on 28 December 2026: my ports of WRC 3 (`4415305`), WRC 4 (`23eef88`) and WRC: Rally Evolved (`0a0cdae`). WRC 3 and WRC 4 have the same tools and patches, apart from
names, sums, routes, the key labels in `driving-keys.patch` and `light-receiver-depth.patch`, which only WRC 4 has. This game is older than all three and follows the first WRC, so it may be closer to that one.

## Independent of the game

The translator and runtime, and the patches for sound, pads, window, memory card, setup, vector arithmetic, uploads and drawing speed. Backend, build, setup, package, controller list and
RecompLauncher tools. `probe.py`, `pilot.py` (it takes the car's address as an option and searches the path), `perf.py`, `sheet.py` and `together.py`. No patch in the list depends on a fixed address of a game; those that look into its code search by form.

## Bound to a game, in the order in which it is needed

| Step | What | In the sister games | Here |
| --- | --- | --- | --- |
| 1 | **Is the boot program packed?** | Packed in WRC 3, WRC 4 (`0x400000`) and Rally Evolved; plain in WRC 1 | Decides between the setup of WRC 3 (translate from memory) and a plain translation in advance, as in my other ports. `tools/inspect_disc.py` shows the segments |
| 2 | Entry points | Packed games learn them while running. WRC 1 has constructors behind the data, known only to a table | If plain: scan with `scan_entries.py` of Kaido Battle 2 or Initial D, real code sections only. In the American WRC 1 the constructors begin exactly where a block with a kernel patch ends. Kaido Battle 2's scan joins code less than 16 KB apart and drops ranges that write the TLB, so it would probably lose them: start from the pointer table behind them |
| 3 | Settings of the runner | `PS2_VU_DEFER_XGKICK=1` in all three; `PS2_LANGUAGE=1`, without it menu labels were missing; `PS2_INTERP_RANGE` in Rally Evolved is an address and is not copied | Compare each with and without. Kicks: a car close up and a road scene, both forms from [FINDINGS](FINDINGS.md). `PS2_VU_DEFER_XGKICK=1` sends the packet at the next kick or at the end of the program. `vu-xgkick-delay.patch` of my other ports waits for one pair only and misses the second form |
| 4 | Route to the menu | Frames of language, card question and title differ in each game | From captures, blank card. Then `tests/boot.sha256` |
| 5 | Route into the first stage | Quick Race in WRC 3 and WRC 4 | Shortest way into a stage; then the first driven stretch |
| 6 | Car matrix, stage path, stage clock | `pilot.py --car ADDRESS`; path descriptor {3, count, pointer} with 32-byte records 5 m apart | Search the form of WRC 3 first, then the table of lines of WRC 1. Units and steering limits again. `tools/road.py` in my port of the first WRC searches that table by form (from WRC-Recomp, MIT; tried on made-up memory only). Forward is +z of the car matrix in WRC 1 and -z in WRC 3: check the sign before the steering |
| 7 | Programs of the first vector unit | `BLOCKS` in `tools/vu0.py`: sum of a 4 KiB block and three start addresses | First count the calls (`PS2_VU0_STATS=1`). None: drop the second build. Otherwise block, starts and `PS2_VU0_VERIFY=1` |
| 8 | Route for the setup | `tests/prepare.route` and `ROUTES` in `tools/game.py` | A stretch that meets most programs of the second unit. WRC 3 and WRC 4 are getting a table of those programs (`tools/vu1.py`); this game needs its own, or the check whether theirs are in it |
| 9 | 16:9 | `game-format.patch` finds the option by code with 0.75 and 0.5625, two known forms | It does nothing if neither form is there. WRC 1 uses 4/3 and 16/9, so expect a third form |
| 10 | Wide race camera | `wrc-wide-camera.patch` finds one function by its instructions; off by default | Leave off; other patches need its lines |
| 11 | Shadows, headlamps, road filter | `shadow-*`, `light-receiver-depth` (WRC 4 only), `road-filter`, `axis` | Compare pictures with and without on the graphics card at 1x and 2x, against the software renderer |
| 12 | Keys, triggers, wheel | Cross and Square, `driving-keys.patch` | Read the game's own controller page before the labels are kept. Both pedals are switches in the usual setup (STATUS, 30 December): look whether another setup of the game reads pressure or a stick |
| 13 | Scenes for timing | `tests/perf.json` with two recorded scenes | A start and a crowded place, after step 6 |
| 14 | Sums and lists | `PROGRAMS` in `tools/game.py`, tests with capture sums | After the first proven run. They never decide whether a disc is accepted |

Checks that every game needs once: voice starts a second in a recorded race; the first picture against the "F1" note; other discs of the same serial.

## Not carried over

Achievements and the older driving labels (their patches lie in the folder and are not in the list), Rally Evolved's low-spec warm-up scripts, every recording and capture sum.
