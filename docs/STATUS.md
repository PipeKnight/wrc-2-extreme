# WRC II Extreme — status

## 2027-01-02 · Towards 1.0.0

- **The helper thread test on Windows passed** in the workflow (run 53198524548, 735c3d4): 300 pictures in a real window on Direct3D 12 with Microsoft's software device, helpers off and on, 165 s each. It is 100 pictures at 1x since then.
- **The game's controller page was read to its end** (Options, Global Control, Controller functions), in pictures from the main menu: Change view is Triangle, Gear Change R1 and L1, Global Options Start, Replay Options Select. L2 is not named. The gearbox is automatic at first. Not tried: which of R1 and L1 changes up.
- A missing folder of build tools is now named as that and not as a missing `tidied.txt` (from WRC 4).
- The signed files can be made from a branch `release-1.0.0`, as in my other ports.

### Full check of the signed files (run 53208140027, 5e1c47c)

Linux server without a graphics card, busy with other work, real disc SCES-50934. The game was drawn by the processor if nothing else is said. Buttons came from recordings and virtual controllers.

| Part | Result |
| --- | --- |
| Files | 6 checksums and 6 signatures right. The official cover is the icon in the EXE, AppImage, tarball, DMG and ZIP; licences there; version 1.0.0; no personal paths. No game file by name, and none of 62 samples of 64 bytes from the game's program in any file |
| Setup | AppImage, empty folder with a space and a Cyrillic letter in its name, without a compiler cache: 29:19, 560 vector programs, 67 MB afterwards. A second setup ends after 1 s. A file that is no disc image is refused |
| Setup ended by force | twice after 18 minutes: nothing went on, the next one started. It keeps the compiled engine, but translates the game and prepares the vector programs from the beginning |
| From power-on | 5,400 pictures into a stage. Here and in all runs below no vector program was compiled, no code translated and no start address missed while playing |
| New Zealand in the rain | whole stage to the results, 3:33.27, in four parts joined by saved states. 72 of 72 pictures as on 31 December, byte for byte |
| Replay | runs after the stage with its own cameras; saved to the memory card; loaded from it in Archives after a start from power-on, and it plays |
| Championship | saved after round 1, loaded after a start from power-on with the same points, on to the Swedish Rally's service area |
| Split screen | two virtual controllers, from the menu into a race for two in Monaco |
| Choices | 20 of the launcher profile and the start window, 150 pictures each, and the setting arrives in the game. Not Direct3D 12 |
| Window | Vulkan drawn by the processor, real key presses: F5, F8, Esc opens the pause menu and closes it, F1, 16:9, wide camera, full screen, closing with exit 0. A second start keeps the format |

- **Cyprus looks dark** in the slopes' shade: mean light 33 to 46 of 255 at the start of the stage, 34 to 83 later on, against 60 to 75 in rainy New Zealand. The processor and Vulkan draw it alike (mean difference 0.3), and 10 later pictures are the same as in December. No picture of a PlayStation 2 was at hand to compare.
- **Left out:** the Windows EXE with the real disc on Windows, every graphics card, speed, sound by ear, a Mac.
- **Python 3.9 on a Mac:** `ignore_cleanup_errors` in `tools/desktop.py` needs 3.10. Apple's tools bring 3.9, and there the setup would end with an error after compiling (found in ps2nr's tests, read here, not tried). The README names `brew install python`; the repair comes with the next version.

## 2027-01-01 · Helper threads on two slow cores: leave them off

Sweden in the snow, two slow cores (i5-13500, E-cores), strong NVIDIA card, Linux with Vulkan, no speed limit, a quiet server. Eight rounds, off and on in turns, about 620 pictures each; middle values:

| | off | on | on against off, round by round |
| --- | --- | --- | --- |
| 1x, pictures a second | 94.8 | 95.1 | +0.3 % (−3.2 to +4.2) |
| 1x, slowest 2 % of the pictures | 56.8 | 57.6 | +0.3 % |
| 1x, most memory | 503 MB | 746 MB | |
| 2x, pictures a second | 80.2 | 79.0 | −1.5 % (−3.9 to +3.0) |
| 2x, slowest 2 % of the pictures | 49.8 | 49.3 | −1.6 % |
| 2x, most memory | 518 MB | 768 MB | |

- **So on two cores they stay off.** They gain nothing at 1x, lose a little at 2x and take about 245 MB more. Both cores are already busy: a picture costs 20.5 ms of processor time at 1x and 24.4 ms at 2x, shared by two cores. The helpers move work, they do not save any.
- On four cores they can gain, see the next section. Three cores were not tried.
- The speeds here are higher than in the sections below because nothing else ran on these cores. Compare only figures of the same run.
- **Not checked:** Windows, Direct3D 12, a weak card, processors with two cores and four threads, other stages.

## 2027-01-01 · Helper threads to switch on, and a setup log that says more

**Helper threads on Windows, on trial.** Two more threads share the work of drawing. They are on by default on Linux and off on Windows. `--helper-threads on` switches both on, `off` both off; the same choice is in the Windows start window and in the launcher profile. Nothing changes for players who leave it alone.

- `helper-wait.patch`, unchanged from Rumble Racing: showing a picture can send the window a message, and the window's thread was waiting for the helper, so the game could stand still for ever. Now it answers while it waits.
- **Why:** with both on, four slow cores gave about 72 instead of 63 pictures a second at 2x and 75 instead of 46 at 3x in Sweden's snow. Measured on Linux with Vulkan, before this patch; see the next section.
- **Pictures:** Sweden in the snow, 2x, drawn by a software card with Vulkan: helpers off, on, and on with the hand-over made late by up to 3 ms. 8 of 8 pictures, 20 apart, are the same as from the build before. `ps2tilelisttest` passes.
- **In the workflow on Windows** the packaged runner shows 100 pictures at 1x in a real window on Direct3D 12 (Microsoft's software device) with a message to the window before each one, helpers off and on. It passed there, see the section above.
  My first version of this test was worth nothing: its made-up program never switched the picture output on, so no picture was shown and the old wait would have passed too. Found while the patch was taken over into Rally Evolved, whose test (03ed7f2) has the missing part.
  Now the program switches the output on, every picture counts, and fewer than 60 is a failure. Tried on Linux with a software card, 300 pictures at 2x: 0 handed over before, 300 now, helpers off and on. 300 at 2x took Rally Evolved's test about 220 s a round on GitHub, so it is 100 at 1x here; the limit is 600 s. Rally Evolved's test, with its engine on Windows and an NVIDIA card, stands still with the old wait and passes with the patch.
- **Not checked:** the game itself with them on Windows, a real card there, full screen, closing the window while they work. They take about 245 MB more memory (measured later, section above).

**The setup log** now begins every line with the minutes and seconds since the start and ends with the whole time. Before "Graphics card ready" it names the processor and the graphics card. What the player and the launcher see on the screen stays as it was, apart from those two lines. Unit tests cover both.

## 2027-01-01 · Speed beside WRC 3, and Sweden in the snow

A player finds this game slower than WRC 3 and 4, most of all at 2x in Sweden's snow. **Side by side on the same computer it is not slower; it does less work in every picture.** So the cause on that PC is still unknown. Its game log is needed.

**How it was measured:** recorded drives of both games, Linux, Vulkan, a strong NVIDIA card, slow cores, no speed limit, a busy server. Runs next to each other can be compared; runs an hour apart differ by up to 30 %. Snow is the real weather of Sweden's third stage here and of SS2 in WRC 3.

| Snow | WRC II | WRC 3 |
| --- | --- | --- |
| 1x, two cores, pictures a second | 64.7 | 59.1 |
| 2x, two cores | 55.1 | 47.8 |
| 2x, two cores, threads as on Windows | 56.1 | 50.4 |
| 2x, processor time a picture, all threads | 35.6 ms | 41.1 ms |
| 2x, time on the card, three rounds | 5.9 ms | 9.4 ms |

**Work in one picture:**

| | II, clear | II, snow | 3, snow | 3, start | 3, crowd |
| --- | --- | --- | --- | --- | --- |
| Shapes | 29,100 | 42,200 | 48,800 | 101,300 | 96,700 |
| Drawing calls | 602 | 792 | 723 | 2,560 | 2,316 |
| Batches on the card | 21 | 21 | 90 | 89 | 88 |
| Textures from memory | 278 | 297 | 411 | 416 | 380 |
| Palette loads | 333 | 371 | 835 | 4,065 | 3,905 |
| Vector programs started | 1,546 | 2,484 | 2,707 | 7,396 | 6,860 |
| Waits for values from the card, late or interpreted vector programs | 0 | 0 | 0 | 0 | 0 |

**Where the processor time goes** (2x, threads as on Windows, ms a picture, by thread):

| | II, clear | II, snow | 3, snow | 3, start |
| --- | --- | --- | --- | --- |
| Drawing | 11.5 | 14.6 | 17.2 | 31.4 |
| Game and I/O processor | 8.9 | 10.2 | 11.1 | 15.1 |
| Vector programs | 5.4 | 8.7 | 9.1 | 14.8 |

- **The drawing thread is the limit.** The game waits for it, not for the card. Up to about 4 ms of it at 2x is a copy of the finished picture that only this test makes: with a real window the card shows the picture itself.
- **Snow is dear:** the snowy stage needs a quarter to a half more processor time than the clear one, and 1.4 ms more on the card. They are two different stages, so not all of it is the snowfall. The flakes' own vector program takes 1.1 ms; the rest is more shapes, and with them longer tile lists.
- **From 1x to 2x** the tile lists grow most, in both games: 2.5 to 5 ms in the snow.
- **The wide race camera costs nothing that shows:** 1.4 % more shapes, the same speed in two rounds each of Sweden and Cyprus at 2x.
- **Drawn by the processor** (four cores, 1x): 530 to 560 ms of processor time a picture here, 600 to 645 in WRC 3, nearly all of it drawing.

**Are the speed patches active?** All of those that WRC 3 and 4 have are in `patches/order.txt`. Switched off one at a time in the snow, two rounds, and instructions counted (they repeat exactly):

- `strip-blocks`: active, 2 ms a picture less on the drawing thread.
- `vif-quick-commands`: active, but only 0.14 % fewer instructions.
- `iop-held-blocks`: no instruction less. This game's sound driver never gets into the state it is for. `fast-fifo` and `vu0-known-flushed`: no difference either.
- `gpu-same-palette` and `late-depth`: no difference in this scene. The second helps only with the sun in view, see 30 December.
- `gs-native32` and the patches around it work only at 1x on Intel cards, in all these games.

**Repair first:**

1. **The two helper threads on Windows.** `PS2_TILE_THREAD` and `PS2_GPU_SUBMIT_THREAD` are on by default on Linux and off on Windows. Both on, four slow cores, Sweden in the snow, pictures a second in two rounds:

   | | off | on |
   | --- | --- | --- |
   | WRC II, 2x | 62, 64 | 65, 79 |
   | WRC II, 3x | 47, 46 | 85, 66 |
   | WRC 3, 2x | 55, 54 | 65, 69 |
   | WRC 3, 3x | 44, 38 | 58, 56 |

   On two cores they brought nothing. They can be switched on since then, see the section above. Still needed: a try on real Windows with Direct3D 12.
2. **The tile lists at 2x and more,** the part that grows with the resolution and with the snow. No remedy is known yet.

**Not checked:** Windows, Direct3D 12, AMD and Intel cards, a weak card, full screen. All of these may explain the player's impression, and none of them can be seen here.

## 2027-01-01 · One choice for the picture format

The wide camera is now one of three values, with the words and options of WRC: Rally Evolved. The default is 4:3, the picture as the game has it.

| Value | Option | `keys.ini` |
| --- | --- | --- |
| 4:3 | `--original-aspect` | `picture_format = 4:3` |
| 16:9, stretched | `--widescreen` | `picture_format = 16:9` |
| Wide race camera: more road, nothing stretched | `--wide-camera` | `picture_format = wide` |

- **F1** (Display settings) keeps the choice in `keys.ini`. The Windows start window shows what is in there, and a change made in it is handed on with `--remember-picture`, so both always agree. An option without that word counts for one run and locks the line in F1.
- **The launcher profile** gives no option for 4:3, as in Rally Evolved. The choice in F1 counts then.
- 16:9 chosen in the game's own options still works with 4:3: the window follows it.
- **Tried in a window** with real keys, drawn by the processor through Vulkan: switched in F1 from 4:3 to 16:9 to wide, in a race (1680x720, then made 1300x700) and in the main menu. A window of the program's own size grows from 960x720 to 1280x720. The race fills the window at both sizes; the menu is stretched only at 16:9 and has black sides with the wide camera. The choice is in `keys.ini` afterwards, and another start takes it from there.
- In the first picture after the switch to wide, the displays are there twice: the game blends it with the picture before. In the next one looked at they are there once.
- `ps2formattest` has 60 checks; the settings of the page are in `ps2displaysettingstest`.

**The start window** is right in the workflow's picture on Windows (run 53173302681), except that the last words of its hint were cut off. The hint now gets the height that its text needs. With `START_WINDOW_CHECK=100` the window names every text that does not fit, and the Windows test fails on one; it also checks that a text that is too long is noticed. The first run with this check (53188990867) failed: it counted space around every label that is not drawn. Now the text itself is measured, in the way it is drawn.

**Not checked:** the window with that change. It is compiled and tested only on Windows, in the workflow. Full screen, Windows and a graphics card were not tried with any of the three values.

## 2027-01-01 · The wide camera, and the speed at 2x

**The wide camera is in** (`wide-while-driving.patch`), off by default. Where it is chosen: see the section above. How it works is described in the patch.

- **When it is wide:** while the game's byte for a stage (0x264C44) is 1 and a large scene was drawn in the last eight fields. That byte is 1 in all 15 saved states of stages and replays, in the results and after retiring. It is 0 in the seven of menus and service areas, one of them after a championship.
- **Looked at,** drawn by the processor in a window of 1680x720, 40 to 60 frames from saved states: driving in Cyprus, the finish against the sun, the results after a rainy stage, the pause menu, the start in Sweden, a replay. All fill the window; the car and the displays keep their shape, and the glare of the sun stays at the sun. The main menu and the service area stay 4:3.
- **The pause menu** stands in the middle, in front of the wide race. At 1x very small letters, such as the "mp/h" at the dial, lose some of their lines when they are moved together.
- **Off, or on in a 4:3 window:** the same pictures as the build before (4 of 4 each).
- `ps2formattest` has 57 checks now, among them the value 1.0, 16:9 chosen in the game, and a quick save made with the wide camera and loaded without it.

**Not tried:** the other cameras, split screen, driving in rain and at night, a graphics card, and whether it costs speed.

**2x on the graphics card** (NVIDIA RTX 4000 SFF Ada, Vulkan, slow cores of a busy server, 440 pictures each, without the speed limit; 50 a second are needed). The figures are too low by what the other programs took:

| Scene | Two cores | All eight slow cores |
| --- | --- | --- |
| Cyprus | 43.7 (others took 18 % of the cores) | 38.2 (81 %) |
| Monaco | 26.4 (46 %) | 32.8 (84 %) |
| Sweden | 44.4 (27 %) | 45.7 (82 %) |

With `programs-later` the first picture came after 9 seconds instead of 37 when the driver had no programs stored. Old and new build draw the same at 2x (6 of 6 pictures). Direct3D 12 was not measured.

## 2027-01-01 · A wide race camera: what it needs

Read from the unpacked program in memory and tried with changed saved states. It is built now, see the section above; this one is the reasoning.

**One value sets the shape of the picture.** It is at 0x2642C8 (global pointer - 0x7F28): 0.75 for 4:3, 0.5625 for 16:9, height divided by width. The option writes it at 0x17946C and 0x179470, and `game-format-wrc2.patch` already finds the address by that code. Who uses it:

| Place | What for |
| --- | --- |
| 0x10A90C, 0x10B554 | the two functions that set a camera up; both take its horizontal scale from this value |
| 0x10BDDC | the edges beyond which things are left out |
| 0x18582C, 0x1DC050 and 0x108130 to 0x108BD0 | what has to stay round or keep its slant on the screen; what exactly was not looked at |
| 0x18F8A8 to 0x18FD8C | keeps the value, sets it to 1.0 for a picture of its own, and puts it back |

**Tried:** the value for 4:3, 16:9, 21:9 and 32:9 in a saved state in Cyprus, and for 4:3 and 21:9 in Monaco, 60 frames each, drawn by the processor. The car keeps its shape, more road and scenery appear at the sides, and the pictures looked at have no holes, also at 32:9. Clock, arrow, table and dial are stretched.
So the game needs less than WRC 3 and Rally Evolved, where the camera code itself had to be recognised.

**What a repair needs:**

1. In `wide.hpp`, with the wide camera on: write height divided by width of the window to the address that `Format` has found. Only 0.75, 0.5625 and the value written before may be replaced. At 1.0 nothing may change, neither the value nor the shape of the window: the game is between 0x18F8A8 and 0x18FD8C then.
2. Displays: `wide::instruments()` recognises 58 groups of drawing commands in a frame of the race, all of them displays. It misses seven small sprites at the table and the dial, whose first corner has a leftover depth. Without the condition for the depth it takes exactly these seven as well, and nothing of the scenery. One frame was looked at, in Cyprus with the camera behind the car.
3. Menus: text and fields are recognised too and would stand in the middle in their right shape. The moving picture behind them would be stretched. Either that is accepted, or the window goes back to the shape of the game while no race is drawn; how to tell the two apart is open.
4. A choice in the start window, in RecompLauncher and as an option of the program.
5. Tests: `ps2formattest` with made-up memory for the value, 1.0 included; then pictures of a race with each camera, split screen, replay, the menus, rain and night, and a change of the window's size while driving.

**Not known:** the speed with more scenery in the picture, and whether things appear late at the edges while driving along, as they can in Rally Evolved.

## 2027-01-01 · The setup waits as long as something moves

Three steps of the setup had a limit for their whole time: 90 minutes for translating the unpacked game, an hour for the vector programs, and 10 minutes for the graphics programs. A slow computer could lose its setup, or a part of it, that way although it was still at work.
Now only silence counts: an hour without a new log line or a new translated file, 10 minutes without a log line for the graphics card and for the first picture. The form (`Alive` and `run(quiet=)` in `tools/together.py`) is the same as in my port of the first WRC.
`tests/test_tools.py` plays this with a made-up game and clock: more than two hours pass, pauses of 50 minutes too, and one that stands still ends an hour after its last sign. The old code fails there.
With the real game on Linux the first picture and the translation of the unpacked game (5 minutes) went through with it, and all 560 vector programs (27 minutes in all on a busy server, 8 compile jobs). **Not tried:** the graphics card step with the new form.

## 2027-01-01 · A start window with settings on Windows

Started without options, the Windows program now shows one window instead of the choice of a file: disc image, full screen, resolution, VSync, controls and graphics interface. It remembers them in `start.txt` in the game's folder.
"As set in the F1 menu" gives no option, so the choice in the game's menu counts. It can be switched off; `--settings` or Ctrl held at the start brings it back. An image that is not there or is another game is named in the window, which stays open.
Auto is offered here and in the RecompLauncher profile; until now only `--scale auto` reached it. There is no switch for 16:9, because the game has its own (Options, Visual); the window says so.

`packaging/StartWindow.cs` knows nothing of this game: `Launcher.cs` hands it the names and the list of settings, so my other ports can take the file as it is. The idea is the start window of my Rally Evolved port.
`tests/windows_folder.py` uses the window as a player would, and `tests/test_tools.py` checks that the program knows every option it can give.
GitHub's Windows built the window, and the test with it passed there (run 53161333002). A picture from that run shows every line whole. **Not tried yet:** the window in front of the real game, a screen with larger letters, and Ctrl held at the start.

## 2027-01-01 · Old key files, the first start, and Auto

- **An existing `keys.ini` loses the old Esc too** (`esc-pauses-only.patch`). Where the line of triangle still has exactly the old keys and Esc is also on start, Esc goes from triangle. Every other line stays, also chosen keys. It happens once; who puts Esc back keeps it.
  The Esc change itself moved into this patch, so `driving-keys.patch` is again the same as in my ports with releases. The file also applies to the sources of the first WRC and of WRC 3; not tested in those games.
- **The first picture no longer waits for all resolutions** (`programs-later.patch`, from my WRC 3 port). The game builds the graphics programs of the chosen resolution first and the others while it runs. The setup still builds all of them, and now waits up to 10 minutes for it instead of 3.
- **The old shader compiler of Windows is the last choice** (`old-compiler-last.patch`, from my Rally Evolved port): without DXC, Vulkan comes first.
- **Auto does not count pictures while vector programs are being compiled** (`auto-compiling.patch`, from my TOCA Race Driver 3 port). It took the slow way for a slow graphics card, went to 1x and stayed there.

Checked on Linux: the patches apply from scratch and the game builds. `ps2padtest` has no failure in all four layouts (219 checks with the classic one), nor has the new `ps2autoscaletest`, which the package check now runs as well.
**Not tried yet:** the game with these patches, on a graphics card or on Windows.

## 2027-01-01 · Esc no longer moves the camera

A player who tried a build of these sources saw the camera change when Esc opened the pause menu. Esc pressed Start and Triangle together, and Triangle is the view button. Tried from a saved state while driving in Cyprus, drawn by the processor:
Start alone pauses and goes on with the same view. Both together pause too, but the camera is further back then, also after the pause. Esc is now Start alone, as in my WRC 4 port; in the menus C and Backspace go back. `ps2padtest` checks the key.
Not tried: the changed build in the game with a real keyboard. What happens to an existing `keys.ini` stands in the section above.

## 2027-01-01 · The final form of the disc reader

`disc-beside.patch` is now the form of my engine ps2nr (dfd8b2b), which joins what my ports found. Against the form described further down:

- It reads ahead only as far as a row of reads is long already, 4 MB at most, instead of 4 MB at once. While loading a stage my old form fetched 72 MB in 1,167 reads for the 13 MB that the game asks for. The list of these requests replayed through the new one gives 24 MB in 375 reads; measured in ps2nr, not in this game.
- Only the missing part of a request is read, files and the disc stream are fetched ahead too, and the thread stops before the program clears its data. Without the last one its test crashed on Windows at the end.
- `ps2discbesidetest` now also checks the emulated disc drive tick by tick. The package check runs it twice, the second time as on a busy computer.

**Not tried yet in this port:** a run with the real disc. It has to show the same pictures, sound and saved state as before. The tables below are from the old form.

## 2027-01-01 · The finished Windows EXE, from an empty folder into a stage, under Wine

The EXE of the package run 53113313722 (0f7d118, SHA-256 `3e14dcb5…`), Wine 9 on Linux, the real disc, drawn by the processor, files in the usual place, a Cyrillic letter in the folder of the program and in the name of the image:

| Step | Result |
| --- | --- |
| `--where`, a wrong file, the real disc | names the folder; refuses the file and says why; the same bytes as the published image of SCES-50934 |
| `--prepare` | 2,336 s with 4 jobs on a very busy server; 560 vector programs ready |
| Clean-up | CMake, Ninja, the downloads and the build's own files are gone; 485 MB are left |
| `--prepare` again | nothing to do, 5 s |
| `--direct`, 5,400 pictures with a virtual controller | films, language, menu, loading, 28 seconds of a stage in Cyprus; 0 vector programs compiled, 0 code translated, 0 start addresses missed |

Not shown by this: PowerShell and `curl.exe`, which Wine does not have. The four tools and three libraries were put in place beforehand, with the checksums that the package asks for; GitHub's Windows fetches them with the same EXE in every package run.
Also not: a graphics card, Direct3D 12, sound, the window that asks for the folder, a real Windows PC.

## 2027-01-01 · What is still compiled while playing, and a slow disk

**Nothing is compiled while playing** in what was tried. The setup ran from the real disc as a player runs it, and the game then used only the folder that it left. It found 560 vector programs in the unpacked game and prepared them all. Counted afterwards:

| Run | Vector programs compiled | Game code translated | Start addresses missed |
| --- | --- | --- | --- |
| New Zealand, rain, whole stage | 0 | 0 | 0 |
| Sweden, night, whole stage | 0 | 0 | 0 |
| Cyprus and Monaco, part of a stage each | 0 | 0 | 0 |
| From power-on, and the service area | 0 | 0 | 0 |

The port accepts one edition, SCES-50934. The setup searches the player's own program, so one with another checksum would be prepared in the same way; no such disc was there to try. Not covered: the other countries with this folder, split screen, and what the
graphics card's driver compiles for itself (these runs drew with the processor). The Fast and the Furious also prepares the starts of loops. That would be 103 more places here; no run has needed one.

**The disc image is read beside the game** (`disc-beside.patch`, from my Rumble Racing port). Until now a read ran on the game's own thread, and a slow disk stopped picture and sound. Tried in a window with every 15th read made 0.7 seconds slower, processor renderer, real disc:

| | Waited for the disc before | Now |
| --- | --- | --- |
| From power-on through the films, 2,500 frames | 28.1 s | 2.7 s |
| From the menu into a drive in Cyprus, 1,450 frames | 9.2 s | 12.0 s |

Films gain much. Loading did not: it jumps about on the disc, and reading ahead adds reads, each of which can be one of the slow ones in this test. While driving, the two stretches that were counted read nothing from the disc.
The game sees the same either way: 15 and 25 pictures and the saved state are equal byte for byte, with a fast and a slow disk, with and without the patch.
An earlier form of mine let the game run on when a read was late. One read that came 119 ms late then sent the same recorded drive another way, so it was dropped before any commit. Not tried: a hard disk that really sleeps, Windows.
`PS2_DISC_BESIDE=0` in `switches.txt` switches it off.
Its first test without a game failed on GitHub's Windows and macOS (run 53102958345). That was the test: its made-up disk slept 1 ms for a read, which Windows turns into a tick of 15.6 ms, as long as a picture of the made-up film, so no reader could get ahead.
With that tick imitated on Linux the same check failed 5 times of 5. The new test, from my Kaido Battle 2 port, depends on no time. It passes on Linux, there with that tick too, and as a Windows program under Wine; a reader without a lead fails it. It passes on GitHub's Windows, macOS and Linux (run 53110640711).

**Also taken:** `late-answer.patch` from my port of the first WRC, for two slow cores with the sun in view. Its test passes; the gain was measured there, not here. That test was too slow for Microsoft's software device on GitHub's Windows and ran into its limit of 300 seconds there; the newer form from that port draws 10 boxes instead of 100 on a graphics device. `reciprocal-as-divide.patch` from my WRC: Rally Evolved port against dark shapes on the road. This game has no such
instruction in its 24 vector modules, so nothing changes here. Every program that the tools and tests start now names its input, because GitHub's Windows now and then refuses a start without one; `tests/test_input_handle.py` looks at all of them.

## 2026-12-31 · Steering, and compilers after the end

**The game limits the steering at speed.** Read from its memory in the United Kingdom, Crychan R, software renderer, 13 starts, both directions: with the stick at full lock the front wheels stand at about 40 degrees near a standstill, 36 at 28 km/h,
28 at 62, 25 at 76, 22 at 90 and 17 at 110. The way from the middle to full lock takes about 28 frames, half a second, however fast the stick moves. A wheel in this port's wheel layout is a stick for the game and gets both.

**It has a driver for Logitech wheels** (`LGDEV.IRX`, version 1.08 of 20 August 2002) and loads it at every start. The driver knows the product numbers of Formula Force, GT Force, Driving Force and one WingMan, not that of the Driving Force Pro.
Not tried: what the game does with such a wheel, above all whether the half second and the limit go away. Enthusia's `usb-wheel.patch` would show it.

**Compilers after the end** (`stop-compilers.patch`, from my engine ps2nr). On Linux and macOS they went on after the game was closed or killed. Tried with the real game in a window, drawn by the processor, while it translated from an empty folder:
killed, the old build left 4 and 6 compilers, the new one none. Closed, the old build stayed in memory, unseen, for more than two minutes until I ended it, because it waited for its translation; the new one ends in 0.3 seconds. That second fault did not
depend on the system. `ps2exitcompilerstest` checks the first one without a game. Not tried on Windows and macOS with the game.

## 2026-12-31 · Whole stages at night and in the rain, and split screen

**Two whole Time Trial stages** from the menu to the table of results, driven by `tools/pilot.py` with pad input only, software renderer, a picture every 200 frames, all looked at, and the whole sound recorded:

| | Time | Best time | Furthest from the path |
| --- | --- | --- | --- |
| Sweden, night | 4:51.85 | 3:26.44 | 3.5 m |
| New Zealand, Te Akau South, rain | 3:33.27 | 2:18.36 | 3.6 m |

The five splits add up to the time in both. Headlights, snow, rain, drops on the camera, dust, crowds and pace notes look right. No start address was missed. Seven vector programs ran that no earlier run had met, all on the list that the setup prepares.
The sound has no gap and no silence, but 3.4 % (Sweden) and 6.4 % (New Zealand) of the samples are at full scale; see 28 December for the reason. Nobody has listened.

**The same drives on the NVIDIA card** (Vulkan, 1x, `PS2_GPU_SUBMIT_THREAD=0` as on Windows, the recorded pad input), every 200th picture against the processor's:

| | Pictures | Pixels clearly different (more than 24 of 255), mean | At most |
| --- | --- | --- | --- |
| New Zealand, start to results | 72 | 0.02 % | 0.3 %, in the menu |
| Sweden, start to shortly before the finish | 81 | 0.03 % | 0.3 %, in the menu |
| Sweden, from a state before the finish to the results | 12 | 0.02 % | 0.1 % |

All times are the same too. No start address missed, no error of the card. At 2x the whole stage in New Zealand (70 pictures) shows the same with finer edges. Not with Direct3D 12.

**Split screen** with two virtual controllers (`PS2_PAD_SCRIPT`), software renderer: Head to Head, country, stage, car, both drivers, then 35 seconds of a race in Monaco, Turini/La Bollene. Both halves draw, each player drives alone, the positions change, each
controller has its own vibration, and a car off the road is put back. Real controllers were not tried.
A controller that is pulled out pauses the race with "A controller has become detached"; plugged in again, the game says so and its menu opens. Driving on after that was not tried.

**After the results:** "continue" leads to the replay. From there Start leads to the main menu, without an offer to save. Select, "save replay" saved the drive in New Zealand on a blank card, which the game formats first. After a start from power-on
Archives listed and loaded it, and it played for the 49 seconds that were recorded, with rain, headlights and changing cameras. It was not compared with the drive up to the finish.

**From a drive back to the main menu** (Start, "Exit to main menu", where "Are you sure?" begins with NO), software renderer, a virtual controller that only holds the accelerator, a picture every 50 or 100 frames, no fault seen and no start address missed:

| Mode | Begun | Drive |
| --- | --- | --- |
| Quick Race, Cyprus | main menu | 28 s |
| Head to Head, Monaco | main menu | 35 s |
| WRC Challenge, Monaco | main menu | 21 s |
| Custom Rally, Monaco | main menu, through the editor and the service area | 26 s |
| Time Trial, United Kingdom | state just before the start | 21 s |
| World Rally Championship, Monaco | state in the stage | 20 s |
| Custom Championship, Monaco | main menu, through the editor and the service area | 26 s |

## 2026-12-31 · Folder choice, clean-up and Display settings

**Choice of the folder on Windows.** The first start asks where the game's files go. `packaging/GameFolder.cs` and `tests/windows_folder.py` are those of my The Fast and the Furious port, by way of WRC 3 (e3ff5fa). `--move` or Shift at the start moves everything, `--where` lists it.
With `--data-dir`, as RecompLauncher starts the game, nothing changes. A finished build stays valid when it is moved together with its compiler. The start program was compiled with Wine Mono and tried under Wine: `--help`, `--where`, `--move` without files, the real disc and a wrong file. Not run on Windows yet; the package run does that with a made-up disc.

**Clean-up after the setup.** `tools/tidy.py`, from the same port: when the game is ready, the files of the build are set aside, the game starts once unseen without them, and they are deleted, or they come back. On Windows CMake, Ninja, the downloads and the parts of the compiler for other systems go too.
Checked on Linux with the real disc, software renderer: a setup that had been stopped by force while it prepared the vector programs left nothing running, and the next one went on and was ready after 1,014 seconds on a busy machine. The compiled game takes 52 MB instead of 204.
It starts without the build files (400 pictures), and a second setup has nothing to do after 1 second. Not tried: code that turns up late after the clean-up.

**Rain and night.** Every stage has a weather number. The first Time Trial stage of all 14 rallies was started in weather 0, 1 and 2 (the number changed in memory at the stage choice) and driven for 5 to 16 seconds, software renderer, two pictures each, all looking right. New Zealand has rain and the United Kingdom fog in weather 1.
In weather 2 eleven rallies are at night with headlights; Argentina, Kenya and San Remo stay light. Every vector program that ran is on the list that the setup prepares (113 to 126 of them in fog and at night in the United Kingdom, then 47 new ones in the other runs), so none would be compiled late or interpreted there. Not whole stages, and not on the card.

**Display settings in F1** (`patches/f1-display-settings.patch`, from Battle Gear 3): full screen, window size, VSync, less input lag, pictures a second. Tried in Monaco with real key presses in a window, drawn by the processor, through WebGPU and through SDL: VSync, less input lag and the speed line change at once
and are saved, and less input lag still applies after a restart. With less input lag on and off nothing hung during quick save, quick load, full screen, menu, hidden window and quitting (WebGPU). Not tried: a real screen, a graphics card, Direct3D 12, changing the window size in the game. The speed line covers part of the game's own time in the
upper right corner.

**GitHub runs** no longer fail because recomplauncher.com is down or because AppImage's tools were replaced (`tools/check_schema.py` and the fixed versions of the tools, from Rumble Racing). A finished AppImage has to hold exactly the files it was made from. A unit test compares every file that the workflow names with those in Git: the first run after this change was red because `tests/windows_launcher.py` was missing. The second was red on Linux in `tools/check_interrupted.py`: without a graphics card the kill met the new clean-up. The game is whole there, so the check now
  accepts a receipt at that point if every file in it is right, and closes the clean-up on purpose too. A clean-up that was closed could leave a temporary folder; the next setup deletes it. My own run did not show the red result again, neither before nor after the
  change; a unit test with such a folder fails without it, and a stand-in for the setup met both sides of the clean-up's end and three faults.

## 2026-12-30 · Accelerator and brake are switches

Measured by my session for Kaido Racer, with the pressure bytes of the pad in a recording and the whole memory compared: 20 pressures from 1 to 255 for each pedal in Cyprus, and one run without.

- **Accelerator (Cross):** 28 mph without, 64 with a pressure of 8 as with 255.
- **Brake (Square):** 34 mph without, 10 with a pressure of 8 as with 255.
- With 128 and 255 the whole memory is the same. A shorter look at the accelerator in Sweden gave the same.
- The same method finds an even range in WRC 3 and WRC 4, so it does see a game that reads pressure.

On snow in Sweden the same: 59 mph with every pressure tried from 8 to 255, 21 without, and pressure 1 already does what 255 does.

So on these buttons triggers work as switches, however far they are pulled. The right stick is a real pedal, see below.

The game's own page (Options, Global Control, Controller functions), looked at in pictures from the main menu:

| | DualShock 2 |
| --- | --- |
| Accelerate | Cross, or the right analog stick |
| Brake | Square, or the right analog stick |
| Handbrake | Circle, or R2 |
| Steering | Left analog stick, or the directional buttons |

There is one layout and no option for analog pedals. The other entries are gears, vibration, the list of supported controllers (DualShock 2, Logitech Driving Force, Speedster 2) and a gear stick for the Speedster 2. The lines below "Change view" stand in the section of 2 January 2027. 

**The right stick is an analog pedal** (measured by my session for Kaido Racer in Cyprus, Sweden and Monaco, software renderer, 17 positions each way, distance from the middle 0 to 127): up accelerates, down brakes and reverses, left and right do nothing. Up to 32 nothing
happens, at 40 the accelerator starts at once with 32 % and rises evenly to 100 % at 127, within one per cent the same on all three stages. The brake seems to be the same kind of pedal; that is a conclusion from how the car slows down.
Stick and button work together (Cyprus, from 28 mph, 80 pictures): Cross alone 64 mph, with the stick 48 down 48 mph and the brake lights on, with the stick fully down 21, Cross with Square 22, Square with the stick fully up 23.

**The keys drive** (same place and length): what W and the up arrow send, right stick and directional button together, gives 65 mph like the stick alone (Cross 64); S and the down arrow brake to 2 mph (Square 1). The directional buttons alone do nothing.

**So the racing trigger layout and wheels are analog now** (`pedal-stick.patch`): a partly pressed pedal moves the stick, spread from 40 to 127, and one pressed all the way stays the button. With both partly pressed the brake has the stick and the accelerator counts as
pressed from half its way on. Tested with a virtual controller through the pad protocol (`ps2padtest`); not yet played with a real controller or wheel. The game gives nothing below about a third of a pedal.

## 2026-12-30 · Letters in the folder's name

On Windows, some letters in the path of the data folder, such as a user's name, stopped the setup of our other games, because Python read and printed in the old code page (found in Rumble Racing, shown there on a real Windows). This game had the same
lines. Its launcher and its setup now use UTF-8 (from PipeKnight/rumble-racing 0f781df), and the package test builds in a folder with the letters Ł and И; it passed on GitHub's Windows, Linux and macOS. A whole setup from the disc in such a folder has not been tried with this game.

## 2026-12-30 · Packages on three systems, first speed figures

- **Packages:** the workflow passed on Windows, Linux and macOS (run 52615613007, commit 26efc30). It builds the packages, compares them, and interrupts the setup of a made-up game at 13 places on each system. That needs no disc, so the game
  itself has not run on Windows or macOS.
- **Speed:** three recorded drives, 894 pictures each, no window, no speed limit, efficiency cores of an i5-13500, strong graphics card, busy server. Average pictures a second and the slowest 1 %; full speed is 50.

| Scene | 1x, 2 cores | 1x, 8 cores | 2x, 2 cores | 2x, 8 cores |
| --- | --- | --- | --- | --- |
| Cyprus | 38.2 / 22.3 | 47.3 / 21.9 | 29.5 / 11.1 | 42.4 / 22.7 |
| Sweden | 52.7 / 31.4 | 74.5 / 37.7 | 41.3 / 22.0 | 51.5 / 24.9 |
| Monaco | 34.2 / 21.8 | 41.2 / 20.0 | 24.9 / 14.2 | 31.6 / 16.4 |

  **Too slow for two slow cores.** All threads together take 40 to 43 ms of processor time a picture in Cyprus and Monaco at 1x, which is all that two cores have at 50 pictures. No single thread is the limit there.
- **With all patches below, two slow cores reach 50 pictures a second almost everywhere** (31 December 2026, commit f32f39e). NVIDIA card with Vulkan, 1x, two efficiency cores of 3.5 GHz, no speed limit, 540 pictures of each stage, two rounds. The server is shared, so only
  half seconds in which other programs took less than 4 % of the two cores count. Pictures a second, usual way / without the submit thread as on Windows:

  | | First round | Second round |
  | --- | --- | --- |
  | Monaco | 45.2 (only 3 seconds) / none calm | 56.2 / 58.1 |
  | Cyprus | 52.7 (only 2 seconds) / 57.1 | 57.5 / 61.4 |
  | Sweden | 71.9 / 68.7 | 71.2 / 77.7 |

  Played at 50 a second with two pictures in hand, the second round would lose this much of 10.8 seconds: Monaco 0.15 and 0.45, Cyprus 0.01 and 0.06, Sweden nothing. In that round
  pictures 8382 to 8440 of Monaco took 23 to 25 ms. That is no slow place: measured again with counters for every wait (31 December, two rounds) they took 15.8 and 17.4 ms on average. Without the submit thread, as on Windows, they took 21.8 and
  25.9 ms, but other programs had 27 to 29 % of the two cores and no half second was calm. Five more rounds on the same day: at equal foreign load (25 to 29 %) 48.0, 48.5 and 48.3 pictures a second as on Windows
  and 49.5 and 48.2 in the usual mode. Four calm half seconds as on Windows, all after picture 8511 and so without the sun, had 57.8 to 59.8. A third series, with 28 to 38 % foreign load, had 38.9 to 44.7 as on Windows (five rounds) and 42.7 to 45.0 in the usual mode (three), and one calm half second
  with 53.9. The part with the sun has no calm half second as on Windows yet; this needs a quiet machine. While the sun may be in view (pictures 8286 to 8507) the game still waits once a picture for the card's answer, 3 to 4 ms on average
  in the usual mode and about 7 with `PS2_LATE_DEPTH=0`. Not measured: 2x and higher, Direct3D 12, a real weak PC, rain, split screen, whole stages. The older tables here and above did not see the load of other programs and are only good for comparing two versions side by side.
- **Tried without gain:** translating the game's code with `-O2` or `-O3` (0.6 % fewer instructions, same results, 15 to 36 seconds longer setup) and smaller buffers between the threads (32 to 8, 4 or 2 MB).
- **Where the time goes:** Monaco at 1x with the card, before the patches below, 44.5 ms a picture: copying and clearing memory 10.5, programs of the second vector unit 7.4, drawing commands 5.9, the game's own code 4.9, tile lists 4.0, data
  transfer between the units and threads 3.1, graphics driver 1.6, first vector unit 1.2, I/O processor and sound 0.9, the rest 5.0. The largest single copy hands each picture's data to the card (3.7).
- **Five patches that save processor time** (`vu1-processor-cleanup`, `vif-quick-commands`, `page-shifts`, `masked-unpack`, `iop-held-blocks`), the same files as in my port of the first WRC. Software renderer, 900 pictures of each drive: the
  same cycles and sound, 54 of 54 pictures the same. Without drawing, 2.6 % fewer instructions in all three. How much they gain with the card was measured only in the first WRC, about 3 ms a picture; here not yet. `vu1-cleanup-test-madd`
  corrects the expectation of one test. The package check passes with all of them on Linux and Windows.
- **The largest copy is gone** (`frame-in-place.patch`): a picture's data is written straight into memory that the card fetches it from, on every system. `PS2_GPU_FRAME_IN_PLACE=0` turns it off. Without such memory the data is copied as before.
  - Time, Monaco, NVIDIA card with Vulkan, two efficiency cores, busy server, processor time a picture: 38.3 to 36.3 ms at 1x, 49.2 to 45.1 at 2x; without the submit thread, as on Windows, 39.1 to 36.3 and 47.9 to 43.9.
    The slowest 1 % of the pictures gained little or nothing. Whether the game holds 50 pictures a second on two slow cores is not shown.
  - Pictures: with the version before the last, 84 of 84 the same on the NVIDIA card (Monaco 1x, Cyprus 2x). With this version, 60 of 60 the same on a software card (Sweden 1x): as it starts by itself, without the submit thread,
    with none, with one and with three of its 16 buffers. On the NVIDIA card (Sweden 1x) 84 of 84, the same cases and with `PS2_GPU_HOST_UPLOADS=1`.
  - Whether the systems offer such memory: `ps2frameplacetest` found no wrong word and no device error on GitHub's Windows machine (Direct3D 12, software card) and with Vulkan on the NVIDIA card. The runner with it builds and passes the package check on Windows, Linux and macOS. The game itself has not run on Direct3D 12 with it,
    and how fast the processor reads this memory with a real card's Windows driver is not known.
- **Two patches from my port of the first WRC** (`vu1-madd-no-choice.patch`, `gpu-same-palette.patch`): cheaper exact sums in the vector programs, and less work with palettes and textures.
  - Drawn by the processor, 900 pictures each of Cyprus, Sweden and Monaco: same cycles, same sound, 54 of 54 pictures the same, 1.1 to 1.3 % fewer instructions a picture.
  - On the NVIDIA card with Vulkan 30 of 30 pictures the same (Monaco and Sweden 1x, Cyprus 2x).
  - Time, Monaco 1x, two efficiency cores, busy server, three rounds in turn, processor time a picture: 36.0 to 33.9 ms, of that 1.4 ms on the thread of the second vector unit. Leaving out the palette loads (`PS2_GPU_SAME_PALETTE=0` does them again) made no
    difference that shows here. The slowest 1 % of the pictures hardly changed (19 a second). Whether the game holds 50 pictures a second is still not shown.
- **No more waiting for the card because of the sun** (`late-sun.patch`, on top of `late-depth.patch` and `late-depth-places.patch` from my ports of Enthusia and Rumble Racing). With the sun possibly in view the game reads 32 depth values back in every picture
  and used to wait until the card had drawn everything. In the Monaco recording that is every picture from 8283 to the end at 8499; 300 pictures each of Cyprus and Sweden have no such read. Now the answer is put in its place before the game's next picture asks for
  it. `PS2_LATE_DEPTH=0` waits as before. The addresses are used only with the program they were found in (`LATE_SUN` in `tools/game.py`); any other version waits.
  - Drawn by the processor, 190 pictures of Monaco, 108 of them with the read: same cycles, sound and memory, 19 of 19 pictures the same. A wrong answer would show: with one on purpose only 8 of 19 were the same. The true answer never changed there.
  - The other answer is covered by `ps2latesuntest` with made-up pictures (398 answers, 194 of them not 0) and by the first WRC, where the same patch passed with a changing answer in Sweden.
  - On the NVIDIA card with Vulkan 30 of 30 pictures the same, also without the submit thread, as on Windows.
  - Time from one picture to the next, Monaco 1x, two efficiency cores, busy server, two rounds each, middle of the pictures with the sun: 28.5 and 28.8 ms before, 21.7 and 23.1 after; without the submit thread 33.4 and 28.5 before, 27.2 and 22.0 after.
    50 pictures a second need 20. The slowest pictures are not clearly better. Not tried on Direct3D 12 with the game.
- **The recordings are repeatable:** played back with the software renderer they give the pictures of the original drives, 3 of 3 in Cyprus, 9 of 9 in Sweden and in Monaco.
- **Windows, open editor:** an editor opened from the game with `keys.ini` belonged to the start program's job and was closed with it, unsaved text included. The start program and `tools/together.py` now let go once the game has ended by
  itself (found by my R: Racing Evolution port, second place by my port of the first WRC). `tests/test_windows_end.py` covers it and passed on
  GitHub's Windows machine (commit 4e6b0ed). A real editor was not tried.
- **Progress while the game is translated:** the setup looked for the files in the wrong folder and stayed silent during its longest step. Corrected after my WRC 3 and WRC 4 ports; not yet seen in a setup with the real disc.

## 2026-12-30 · Custom rally, custom championship and car setup on the memory card

From power-on, software renderer, on a card that already held a championship. No missed start address.

- **Custom rally** (one stage in Monaco) and **custom championship** (Monaco, Sweden): saved under a name with "Save complete". After another start from power-on both are listed, load with "Load complete" and show the same content. Neither was
  driven after loading.
- **Car setup** of the service area: the brakes changed from hard to soft, saved as the second file. After another start from power-on they are hard again; loading the file takes 30 seconds of the service time and makes them soft.
- On an empty card the game asks to format it first.

## 2026-12-29 · The setup for players builds the game on Linux

From the packed Linux tarball and the European disc to a finished game, with an ordinary start of the package. The runtime's sources and wgpu-native lay ready in the download folder, so fetching those two was not part of the test.

- **Way:** the program on the disc is packed. The setup builds the runner, lets the game unpack itself in memory without a window, translates it there, and adds the first vector unit's programs in a short second pass (three, all used).
- **Vector programs:** the setup finds them in the unpacked memory (`tools/vectors.py`) and compiles 559. Ten scenes had started 47 different ones in the test build; with the player's build the same ten compiled none late, translated no
  game code late and missed no address: car choice, start in the snow, Kenya, United Kingdom, Cyprus, Monaco, service area, replay, stage results and the flight over a stage. Each is a stretch of 150 to 850 frames, not a whole stage. In the five
  scenes where a picture was taken it is the same as the test build's, one picture each.
- **Two gaps closed on the way:** a program can start where a call made by hand comes back, and a piece of data that looks like an upload command had hidden a whole module. Before that, four of the 47 would have been compiled while driving.
- **Time:** 17 minutes on a busy server, 204 MB on the disk. A later start checks the files in 0.8 seconds.
- **Second start:** while the game runs, another start says "The game is already running. Close it before you start it again." and ends with the number 3. Tried with the package; the message boxes of Windows and of a Linux desktop were not seen.
- **Icon:** the official European cover, see [ICON.md](../packaging/ICON.md). AppImage and tarball are built and start.
- **Closing it at any moment:** `tools/check_interrupted.py` makes up a disc with a small packed program of our own and kills the packaged setup without warning at 13 places: reading the disc, unpacking the sources, building the translator
  (twice), compiling (three times), translating the unpacked game (twice), the first vector unit's programs, preparing the vector programs, checking them, preparing the graphics card. No program stayed behind, every next start went on, and
  the last one finished the build and ran it. The longest pause between two lines of progress was 13 seconds there; with the real disc it was not measured. The real disc's setup was not interrupted.
- **Launcher profile:** the packaged program refuses a wrong file by name and starts the real game with every setting of `recomplauncher.json`, 150 frames each, software drawing, no real window. Not started from RecompLauncher itself.
- **Unit tests:** 47 pass, two only run on Windows.
- **Not checked:** the setup from the real disc on Windows and macOS, a system without build tools of its own.

## 2026-12-29 · The last three menus

Software renderer, from a state in the main menu, 2,200 frames each, no missed start address.

- **Extreme** opens "WRC Challenge" with Monaco, Cyprus, Sweden and Germany, each with a time to beat, then car and driver, and starts a stage of Monte Carlo against a countdown of 25 seconds. It was not driven.
- **Custom Championship** opens its setup and its editor; rallies can be put into the list. None was started.
- **Head to Head** says "Two controllers are required for split screen play" with one controller, as it should. A second controller has not been tried, so the split screen has not been seen.

**Drawing packets, compared further.** `PS2_VU_DEFER_XGKICK` 1 against 0, software renderer, same start and frames. Car choice: 21 of 21 pictures the same. Snow before the start and the service area: all ten differ, by up to a
quarter of the picture, and only 1 is right. With 0, streaks cross the snow and the crowd is missing, and in the service area smeared shapes cover the car and the background. No case was found where 1 draws worse.

## 2026-12-29 · The championship's first stage, driven to the finish

The World Rally Championship starts by buttons: difficulty, players, team, driver, then Monaco with its day's details, the service area and stage 1, Turriers/Selonnet. In the service area, the arrow entry near the end of the list goes on to
the stage. The autopilot drove the 6,016 m on asphalt, at most 3.4 m off the path, in 5:26.04 (professional; last of 21). The five splits add up to that time. No missed start address in 19,000 frames. After the replay come the stage
results (21st, 2:17.06 behind the best time of 3:08.98, which is exact), the standings and stage 2, Pont de Clans/Villars-sur-Var, 14.30 km, which starts without faults; it was not driven. Between the two stages the game offers neither the
service area nor a save. **Not yet seen:** whether the save page also comes after a
finished day.
"Engineers report" sets the car up and takes 2:55 of the service time. Saving and loading of car setups was tried later (30 December).
Start in a stage pauses; the menu offers the options, "Continue" and "Exit to main menu". Select opens another menu with
"continue", "reset car to track" and "retire". Retiring shows the table of splits without the player's times and then the replay, which repeats until its own menu is used. After it come the stage results, the standings of
the first and the last day (the player is out of the rally) and the page "WRC: Save" with "Save & continue". It asks for a name and does not take an empty one.

**A championship is saved and loaded again.** With the name "Y" the page says "Save complete", and the championship goes on with the points after round 1 and the Swedish Rally up to its service area. After a start from power-on with that card,
the setup page of the championship lists the save (Professional, Monaco, stage 6), loads it and shows the same points and the same rally.

## 2026-12-29 · The game's own 16:9 option

By the retail code, the fifth entry of the visual options switches between 4:3 and 16:9. `patches/game-format-wrc2.patch` recognises the code that sets it, which has another form than in the later games. Its test on made-up memory
passes with the patch and fails without it, and in a memory image of the running game it finds the value (0.75, at 0x2642C8). With 16:9 chosen in the game, the patch's search reads it as wide from memory.
A build with the patch starts with the same pictures as before (1,500 frames). Tried in a window on a 1600x900 screen without a window manager, graphics card, in the options menu:

| Window | 4:3 | 16:9 | 4:3 again |
| --- | --- | --- | --- |
| Drawn by the card | 960x720 | 1280x720, filled | 960x720 |
| Drawn by SDL (`PS2_SDL_RENDERER=1`) | 960x720 | 1280x720 | 960x720 |
| Full screen | bars at the sides | 1600x900, filled | bars at the sides |
| `PS2_GAME_FORMAT=0` | 960x720 | nothing changes | 960x720 |

A quick race shows the car in the same shape and size at 4:3 and 16:9; 16:9 shows more at the sides. Not tried: a window resized by the player, Windows and a Mac.

**First run on the graphics card.** The start of the Cyprus stage, frames 3450-4400 at 1x: no errors, no visible faults in 19 pictures. Compared with the software renderer in ten of the pictures: 7 to 19 % of the values differ,
by 0.1 to 0.3 of 255 on average; at most 0.1 % differ by more than 8. **Speed:** only about 19 pictures a second while
driving, on slow shared cores, without a measurement worth the name. The programs of the first vector unit were still interpreted. They are the
same block as in WRC 3 and WRC 4 and are now compiled in: 1,053,956 calls in 450 frames of the stage's start, none interpreted, same pictures. A short run in software took as long as before.
On the card, one run each on slow shared cores under heavy load, the emulation thread needed 29 ms a frame before the start instead of 37 (frames 3540-3780).

**All runs before this one used slow code.** The runner first translates the game without optimisation and is meant to replace that later. In these test runs that never happened, so the figures above are too bad. `tools/probe.py` now asks
for the normal level from the start, as the setup for players does. Measured again on the card, both
versions in turns, twice each, on slow cores of a busy shared server (processor time per frame in ms, start of the Cyprus stage, driving, frames 3840-4380; a frame lasts 20 ms):

| Thread | Slow code, 1x | Normal code, 1x | Normal code, 2x |
| --- | --- | --- | --- |
| Emulation | 33.9 / 33.1 | 13.6 / 13.6 | 13.4 |
| Second vector unit | 11.3 / 11.4 | 11.4 / 11.6 | 11.9 |
| Graphics | 9.6 / 9.4 | 9.1 / 9.2 | 13.4 |

By the clock a frame still took 22 to 30 ms with the normal code, because the server was overloaded. A measurement on a quiet machine is still to be done.

The second entry sets what is shown on the screen while driving; "OSD Off" hides the clock and the dial.

## 2026-12-29 · Saving a replay

After a stage, the replay's own menu (Select) offers to save it. On a blank card the game asks for a name, sees that the card is not formatted, asks twice (the second time with NO as the preset answer), formats it, creates its save
`BESCES-50934WRC` with five replay slots and goes back to the replay. The runner writes the card file. After a start from power-on with that card, the game reads it at the language choice, and Archives lists the replay under its name.

- **Loading:** after the restart the replay loads ("Load complete"). It was not played after that.
- **Settings:** the game saves changed settings when a championship stage begins ("Stage Details", after the service area), and nowhere else that was tried: not on leaving the options, not at a Quick Race and not in the time trial's
  menus. With the music volume at eight of ten, one byte of the save went from 255 to 204. In the July build one page of the menus asks for this. After a restart with that
  card the volume is still at eight.
- **Black in the replay:** for about 15 frames, while the car drives over a camera that lies on the road, only the text line is seen. The game sends far fewer shapes in these frames than usual, so it is probably its own; not compared
  with a console.
- **Quick Race picks its stage itself:** Cyprus from power-on, Australia, Langley Park, when started again after it. Australia is bright, with a sunny sky.

## 2026-12-29 · Menus, and four more rallies

Software renderer, from a state in the main menu, pad input only, no missed start address.

- **Menus that open and draw:** WRC championship (difficulty, players, team, driver, flight over the globe, Monte Carlo, service area with its countdown), Custom Rally with its editor, Time Trial, Archives (best times), Global Options with
  sound, control and visual. Head to Head, Custom Championship and Extreme: see above.
- **Drawn and driven in Time Trial by the test driver,** 1,900 frames each after the start: Kenya, Orian R (1,088 m), United Kingdom, Crychan R (1,329 m), Sweden, Fredriksberg R (1,383 m). The car stayed within 3.6 m of the path.
  Dust, fog with rain, and snow look right in captures 100 frames apart. Monaco, Turriers/Selonnet, on asphalt starts; it was not driven.
- **Sweden's snow is bright,** nearly white: one more sign that nothing dims the picture.
- **Stages with an R** behind their name run against the path in memory. The test driver now turns the path when the car faces the other way. Driven the wrong way, the game warns and puts the car back on the road.
- **The car** is found through a pointer, `[0x28BD54] + 0x60`, then `+ 0x20`, in Cyprus and in these three stages. No address has to be searched for a new stage.
- **Two runs at once** that compile vector programs into the same folder disturbed each other: the compiler stopped without a message in one. The same run alone finished cleanly. Not looked into further; a player runs one game.
- **Saving:** a changed volume stays until the game ends, but with a blank card, leaving the options does not offer to save.

## 2026-12-28 · The loud sound comes from the game's own volumes

A trace of every voice over the start line and the first five seconds of driving: eight to twelve voices sound at once, most with peaks of 15,000 to 32,000 of 32,767. Added up, the peaks reach 130,000 to 316,000, four to
ten times full scale; they do not all fall together, so the real sum is lower. Both master volumes are at their highest (`0x3FFF`), there is no reverb and no volume sweep. The game asks for this level, and a console's sound chip
cuts the sum at full scale as well. WRC-Recomp's author saw the sum pass full scale at the same place in the first game. Nothing was changed.

- **For players:** the port's own headroom setting (3 to 12 dB, off by default) lowers the sum before it is cut. Measured on 31 December with the whole rainy stage in New Zealand, the same drive twice: 6.39 % of the samples at full scale without it, 0.05 % with 6 dB. It is off by default, as a console cuts the sum too.
- **Not checked:** a recording of a console, and listening.

## 2026-12-28 · The dim picture is the game's own look

The world is dim while numbers, arrows and lamps are bright. Nothing was found missing in the drawing, and published pictures of the same edition look the same. Nothing was changed.

- **Published pictures:** the 20 screenshots of `SCES-50934` on [PSX DataCenter](https://psxdatacenter.com/psx2/games2/SCES-50934.html) show the same dim world with bright signs and numbers, and the same boxes over the edges. Mean brightness of 0 to 255:
  20 to 86 there with menus and cockpit, 36 to 85 in 15 captures of my drive. How they were taken is not stated; if with an emulator, they are no proof of a console. None is known to show Cyprus.
- **Press pictures of September 2002** ([Gameswelt](https://www.gameswelt.de/wrc-2-extreme/screenshots/uebersicht-181189/23546)) are brighter, 82 to 161. Their darkest parts are grey too, so the whole picture seems lifted, not the world alone. They are older than the disc.
- **Passes between world and numbers** (frame 3460): depth into the alpha channel; fog by depth through a palette; two blurred copies over the distance. The July build names them `DepthAlphaStencil`, `Fog` and
  `DepthOfField`. None adds light, and that build's list of drawing functions has none that would.
- **Textures and vertex colours:** all of the world uses "modulate". The brightest vertex colour is exactly `0x80`, times one, so nothing above it is cut off. The sky is drawn with `0x80`.
- **Display:** `PMODE` is `0x62`, only the second circuit, no blending. It is set once at the start and did not change in the traced frames. `Flip` copies the picture with `0x80`.
- **WRC 3** in the same renderer has 43 to 90 in twelve captures of its Cyprus start, close to this game. Its passes, and those of Rally Evolved, were not traced.

## 2026-12-28 · One stage from start to finish

Quick Race, Cyprus, Platres/Kato Amiantos, driven by `tools/pilot.py` with pad input only: **5:13.17**. Software renderer, in two parts joined by a saved state (frames 3451 to 12000 and 12001 to 22600; the first
part starts from the state at 3450). No start address was missed and nothing stopped.

- **The sums agree.** The five split times (1:01.57, 1:05.73, 1:03.47, 57.71, 1:04.69) add up to 5:13.17, and the best times to 3:35.02, as the table shows.
- **After the finish:** the look into the cockpit, the results table over a replay, and after Cross the replay with its own cameras.
- **Repeatable.** Hashes: [first part](../tests/cyprus-a.sha256), [second part](../tests/cyprus-b.sha256); the second was driven once. The first 15,050 frames after the start state were driven twice side by side: 61 captures, the pad input and the recorded sound are the same, bit for bit.
- **Road.** The finish line lies about 120 m before the end of the path in memory. At the moments logged up to frame 18500 the car was at most 3.3 m from it.
- **Picture,** looked at in captures 100 to 250 frames apart: road, trees, crowd, fences, sun with lens flare, exhaust flames, dust. No holes and no stretched shapes seen. The car is bright in the sun and dark in the shade.
- **Open in the picture:** a dark dashed line across the rear bumper in some captures. WRC 3 has a white sliver there. Pace notes were not compared with the road.
- **Sound:** 1.2 % of the samples of five minutes are at full scale; WRC 3 had 0.11 %. See above. Nobody has listened to it.

## 2026-12-28 · Menu, and driving in the first stage

Software renderer, from power-on with a blank card, pad input only. No start address was missed in any run.

- **Without input:** legal text, title, language choice, opening film, main menu at about frame 7,800. 8,000 frames without a crash.
- **Into a stage:** Start every 300 frames from 400 to 1900, then Cross every 200 frames from 2200 to 3200. That passes the title and the language choice (English) and picks Quick Race: Cyprus, Platres/Kato Amiantos.
  Start lights, the views around the car, the cockpit, pace notes and the clock draw. The clock starts between frames 3,750 and 3,850, depending on the presses.
- **The car obeys.** Cross held: 61 mph, then it rolls in the first bend. With the test driver it stayed on the road for the first 591 m, at most about 2.5 m from the middle at the moments looked at.
- **Road and car in memory:** WRC 3's form with type 8 instead of 3: 1,038 points, 5,133 m on the level. The body matrix is at `0x1D3BE70` in this stage; whether it is there in others is not known. Forward is minus z.
- **Kicks:** `PS2_VU_DEFER_XGKICK=1` is needed. With 0, stretched shapes cover the sky at the start (frames 3460 to 3500). Away from those shapes both settings
  give the same pixels: car and road in frames 3480 and 3500 do not differ. The first WRC needs 0, because it sends one shape twice as two layers; no such case was found here yet, also not in snow, the
  service area and the car choice (compared later, see above). Compiled and interpreted vector programs give the same pictures there, bit for bit.
- **Boxes at the edges** (times, start lights, a grid) run off the picture. The game draws them from column 0 and to column 512 itself; nothing readable is lost.
- **The picture is dim:** the game's own look, see above.
- **The sound is loud.** In the first 39 seconds of the test drive 0.4 to 9 % of the samples are at full scale, most of them at the start line with the throttle held. See above. Nobody has listened to it.
- **The clock gains 19 ms a frame,** as in WRC 3, so it runs 5 % slow against 50 Hz. The cause in the program was not looked up here.
- **Speed:** not measured. The first run in a stage is slow because about 100 vector programs are compiled once.

## 2026-12-28 · First build and first boot

**It builds and boots.** Without a button pressed, 1,500 frames show Sony's "Presents" text and then the film with the logo of Evolution Studios, both complete and in the right colours. The run ended at its
frame limit, without a crash. 30 captures, 25 different ones.

- **Translation:** the loader was translated when building, the game itself from memory while it ran: two windows of code, the larger one `0x00100000` up. No start address was missed. Files that an exploring run would add
  do not exist yet, because the build ran with `--no-explore`.
- **Modules:** `IOPRP254.IMG` and the studio's `IOP_DVD`, `IOP_IPU` and `IOP_SND` load. `IOP_DVD` reads the archive's table: 2,174 entries, with the two constants 31415 and 27183.
- **Unknown to the runtime:** system calls `0x0D` (3 times) and `0x0E` (8 times) at the start. No effect seen so far.
- **Kicks:** none on the first path yet. The film and the text come over the second and third, so this run says nothing about kicks.
- **How it ran:** software renderer, drawn only around the captures, vector programs compiled. The picture is therefore no measurement of speed.

**Names.** 768 functions of the July 2002 build have exactly one match in the memory of this disc's program, by their instructions with the addresses masked; 704 have several and 1,259 none. The
list stays out of Git.

## 2026-12-28 · The disc is here

**The image is the published one**: `SCES-50934` 1.00, PAL, volume `WRC2`, 4,175,036,416 bytes, SHA-1 `710393806b842f88ab9391ab35b163e821513b46`, the same as Redump 4577. 21 files, none cut off.

**The boot program is packed**, as in WRC 3 and unlike the first WRC: 510,768 bytes, one segment at `0x00400000`, entry `0x00400008`, eight returns in the whole file. SHA-256
`ada42ff42b2f0a6fa9ab8e454ba9c8de52af77cebade31033ec6be47a329ffba`. So the setup of WRC 3 is the right one: translate the loader, then the game from memory.

**Drivers.** The studio's own are three here, `IOP_DVD.IRX`, `IOP_SND.IRX` and `IOP_IPU.IRX`. There are also network drivers (`INET`, `AN986` and others) and `LGDEV.IRX`.

**Symbols.** These three modules still have function names and debug data: 50 functions in `IOP_DVD`, 116 in `IOP_SND`, 11 in `IOP_IPU`. The sound driver gets cars, wheels and camera
from the main program, so its types may help to find the car in memory. Sony's modules have no function names.

**The archive.** `WRC/DATA/DVD.BIN` lists the 2,174 files of `DVD.DAT` (4.17 GB): count, 31415, 27183, then offset, size and name hash for each file, rising by hash; one word is left over. The files
join without gap or overlap and are not aligned to sectors. My port of the first WRC solved the hash; the two constants belong to it. Confirmed here: seven file names from the modules are in the table, and
`ioprp254.img` found that way has the size of the same file on the disc. The port does not need this; the game reads the archive itself.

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
