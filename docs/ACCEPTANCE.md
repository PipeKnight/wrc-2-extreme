# Acceptance

All items are open unless a dated entry in STATUS.md records the evidence.

- [ ] Disc recognised by contents; another game is refused with its name; an image with unknown sums is accepted
- [ ] Boots to the title and menu with repeatable captures
- [ ] A gravel, a tarmac and a snow stage from start to finish with pad input only; pace notes match corners, splits agree with the classification
- [x] (31 December 2026, software renderer) A stage in the rain and one in the dark, with the number of vector programs that were interpreted or compiled late: none. In the first WRC such stages start programs at places that no dry stage in daylight uses (found by WRC-Recomp, d5f953a); interpreted, they were several times slower. The game's texts name weather per stage and a "hidden weather"
- [ ] Result and a rally in progress survive a full restart (a championship after its first rally and a replay do, finished package, 2 January 2027; a rally between two stages was not tried)
- [ ] Speech, engine, effects and film sound; a sane number of voice starts a second
- [ ] Classic pad, analog triggers, wheel and pedals through the guest pad protocol; keyboard keys against the game's own controller page
- [ ] Graphics card matches the software renderer at 1×; higher scales; 16:9
- [x] (2 January 2027, finished Linux package, two virtual controllers) Two players
- [ ] Every accepted edition of the disc tried by itself
- [x] (2 January 2027, 5e1c47c) Windows x64, Linux x64 and macOS arm64 packages from one commit, with the official cover as icon
- [ ] Setup from the real disc with the Linux package and, under Wine, with the Windows EXE
- [ ] Every RecompLauncher setting tried through the profile; its card with all features that the launcher counts
- [ ] Full speed on weak processors, measured on an idle machine
- [ ] A real Windows PC, a real Mac, the test by hand

## What is still missing (begun on 31 December 2026 for a version 0.1.0; the first public version is 1.0.0)

| Point | State |
| --- | --- |
| Disc editions | Europe `SCES-50934` accepted. Japan `SLPM-65284` (also sold as `SLPM-65573`) is refused by name until a copy was tried; three demos and `SCES-50935` too |
| RecompLauncher, 4 features of 4 | the profile has settings, saves, logs and `"opens": "game"`, and passes the site's schema. Every setting was started without the launcher. Missing: the launcher itself and the score on the Developer Hub card, which needs a published version |
| README | brought up to date on 31 December; download links come with the version |
| Icon | the official European cover, cut square, in all three packages ([details](../packaging/ICON.md)) |
| Release text | [1.0.0](RELEASE-1.0.0.md) |
| Windows | the packages are built and checked by GitHub, the game has not run there: Direct3D 12, a real screen, the setup with the finished EXE from the real disc |
| Graphics card | speed measured on one NVIDIA card with Vulkan. No whole stage on a card yet |
| Sound | complete but loud; nobody has listened |
| Two players | split screen runs with two virtual controllers (31 December); real ones not tried |
| Wheel | works as an analog stick. The game's own Logitech driver is not used |
| A person | nobody has played it |
