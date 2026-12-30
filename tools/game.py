"""What the shared scripts need to know about this game."""
TITLE = "WRC II Extreme"
NAME = "WRC2Extreme"  # packages, folders and the memory card
PROJECT = "wrc-2-extreme"
DATA = "WRC2_EXTREME_DATA"
EDITIONS = {"SCES-50934": "--pal"}  # serial of each accepted edition -> video option for the runner
# Other discs of this game that public lists name. They hold other programs, and no copy was here to try, so the setup refuses them by name.
# To allow one after it was tried: move it to EDITIONS (Japan: "--ntsc"). A test then names every other place that has to know its serial.
OTHERS = {
    "SCES-50139": "the first WRC, or an early build of WRC II from July 2002, which has the same serial",
    "SCES-50935": "a European number that only some lists name",
    "SLPM-65284": "the Japanese edition",  # the reissue "Spike the Best" is the same disc and says SLPM-65284 as well
    "SLPM-65573": "the Japanese edition (Spike the Best)",
    "SCED-51304": "a demo (Peugeot special)",
    "SCED-51305": "a demo (press kit)",
    "SCED-51632": "a demo (special demo)",
}
# SHA-256 of boot programs that are not the game, though serial, version and files are the same. Only these are refused by their sum, never an unknown one.
EARLY = {"fa784146371ad404c266a94704708a8be87c8405fe604f5d431d1b566677e4fb": "a preview build of September 2002"}
# SHA-256 of each boot program that this port was tested with -> its version. Others are accepted as well; the log then says so.
PROGRAMS = {"ada42ff42b2f0a6fa9ab8e454ba9c8de52af77cebade31033ec6be47a329ffba": "1.00 (SCES-50934)"}
# SHA-1 of published whole images -> what they are. Only named in the log: an image with another sum is accepted all the same.
IMAGES = {
    "710393806b842f88ab9391ab35b163e821513b46": "SCES-50934 version 1.00, Europe, 4175036416 bytes (redump.org/disc/4577)",
    "f11b4b48276bb910e518c69d933fccb5a5fbfe91": "SLPM-65284 version 1.02, Japan, 4288315392 bytes (redump.org/disc/43787)",
    "9bb35075de6aee58a585ca560e30a77c7b3d3759": "SCED-51304 version 1.00, demo, 760643584 bytes (redump.org/disc/92316)",
    "5860c092b6a1b1fd4f66cf5cf80687d82ce4aea2": "SCED-51305 version 1.00, demo, 1231323136 bytes (redump.org/disc/637)",
    "24bee9642890d06be71bb180bc85e69611f3004b": "SCED-51632 version 1.00, demo, 1236500480 bytes (redump.org/disc/15364)",
}
# From power-on with a blank card into a race: tests/NAME.route and the frame it ends at. None needed: the setup finds the vector programs in memory.
ROUTES = {}

# Where a program asks whether the sun is hidden, by the sum of the program (PS2_LATE_SUN, patches/late-sun.patch): the answer may then come from the
# graphics card later, and the game does not wait for it. A program that is not listed waits, as on the console.
LATE_SUN = {"ada42ff42b2f0a6fa9ab8e454ba9c8de52af77cebade31033ec6be47a329ffba": "70001000,101E50,3,101EC0,101F40,101F80"}
