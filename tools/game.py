"""What the shared scripts need to know about this game."""
TITLE = "WRC II Extreme"
NAME = "WRC2Extreme"  # packages, folders and the memory card
PROJECT = "wrc-2-extreme"
DATA = "WRC2_EXTREME_DATA"
EDITIONS = {"SCES-50934": "--pal"}  # serial of each accepted edition -> video option for the runner
# Other discs of this game that public lists name. They hold other programs, and no copy was here to try, so the setup refuses them by name.
OTHERS = {
    "SLPM-65284": "the Japanese edition",
    "SLPM-65573": "the Japanese edition (Spike the Best)",
    "SCED-51304": "a demo (Peugeot special)",
    "SCED-51305": "a demo (press kit)",
    "SCED-51632": "a demo (special demo)",
}
PROGRAMS = {}  # SHA-256 of each boot program that this port was tested with -> its version. Empty: nothing has been tested yet
# SHA-1 of published whole images -> what they are. Only named in the log: an image with another sum is accepted all the same.
IMAGES = {"710393806b842f88ab9391ab35b163e821513b46": "SCES-50934 version 1.00, Europe, 4175036416 bytes (redump.org/disc/4577)"}
# From power-on with a blank card into a race: tests/NAME.route and the frame it ends at. None recorded yet.
ROUTES = {}
