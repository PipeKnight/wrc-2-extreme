"""Checks of the disc reader and the player's options with made-up images. No game data."""
import argparse
import contextlib
import hashlib
import io
import json
import os
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import time
import unittest
from unittest import mock
import zipfile
import zlib

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import backend
import desktop
import disc
import tidy
import vu0


def record(name, lba, size, flags=0):
    data = bytearray(33 + len(name) + (len(name) + 1) % 2)
    data[0], data[25], data[32] = len(data), flags, len(name)
    struct.pack_into("<I4xI", data, 2, lba, size)
    data[33:33 + len(name)] = name
    return bytes(data)


def sectors(serial=b"SCES_509.34", elf=b"\x7fELF" + bytes(100), gap=0):
    cnf = b"BOOT2 = cdrom0:\\" + serial + b";1\r\nVER = 1.01\r\nVMODE = PAL\r\n"
    volume = bytearray(2048)
    volume[:6] = b"\x01CD001"
    struct.pack_into("<I", volume, 80, 21 + gap)
    folder = record(b"\0", 18, 2048, 2) + record(b"\1", 18, 2048, 2) + record(b"SYSTEM.CNF;1", 19 + gap, len(cnf)) + record(serial + b";1", 20 + gap, len(elf))
    volume[156:156 + 34] = record(b"\0", 18, len(folder) if gap else 2048, 2)  # the real disc gives the size in bytes, not in whole sectors
    return [*[bytes(2048)] * 16, bytes(volume), bytes(2048), folder.ljust(2048, b"\0"), *[bytes(2048)] * gap, *(d.ljust(2048, b"\0") for d in (cnf, elf))]


class Discs(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="images [test] ")
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name)

    def image(self, name, data, before=0, after=0):
        path = self.folder / name
        path.write_bytes(b"".join(b"\xAA" * before + s + b"\xBB" * after for s in data))
        return path

    def test_the_bar_of_the_setup_never_goes_back(self):
        # After an interrupted setup CMake runs again, and Ninja starts to count anew.
        lines = ["[0/2] Re-checking globbed directories...", "[1/2] Re-running CMake...", "[1/2] Building a", "[0/4] Re-running CMake...", "[0/4] Building b", "[1/4] Building b", "[4/4] Linking c",
                 "Translated", "[1/2] Re-running CMake...", "[1/50] Building d", "[25/50] Building e", "[50/50] Linking f"]
        code = f"print({chr(10).join(lines)!r})"
        started = desktop.together.started
        shown = io.StringIO()
        with mock.patch.object(desktop.together, "started", lambda command, **options: started([sys.executable, "-c", code], **options)), contextlib.redirect_stdout(shown):
            desktop.compile_game(mock.Mock(jobs=1, cpu="auto"), Path("slot"), Path("base"), 0.06, 0.26)
        bar = [float(value) for value in re.findall(r"^progress ([\d.]+) ", shown.getvalue(), re.M)]
        self.assertEqual(bar, sorted(bar), shown.getvalue())
        self.assertIn("progress 0.19 Compiling the game, 25 of 50", shown.getvalue())

    def test_every_python_of_the_setup_reads_and_prints_utf8(self):
        # A Python does not hand -X utf8 on to the next one, and in the old code page of Windows some letters of a folder's name stop the setup.
        starts = 0
        for name in ("packaging/Launcher.cs", "tools/desktop.py", "tools/build.py"):
            for line in (ROOT / name).read_text(encoding="utf-8").splitlines():
                if ("sys.executable" in line or "InsertRange" in line) and ".py" in line:
                    starts += 1
                    self.assertRegex(line, r'"-X", "utf8".*\.py"', name)
        self.assertGreaterEqual(starts, 2)

    def test_plain_and_raw_images_give_the_same_disc(self):
        plain = self.image("plain.iso", sectors())
        for name, before, after in (("mode2.bin", 24, 280), ("mode1.bin", 16, 288), ("sub.bin", 24, 376)):
            source = disc.Disc(self.image(name, sectors(), before, after))
            self.assertEqual(disc.identify(source)[:2], ("SCES-50934", "SCES_509.34"))
            info = disc.prepare(source, self.folder / name[:-4], source.file.name)
            self.assertEqual(Path(info["image"]).read_bytes(), plain.read_bytes())
            source.file.close()
        source = disc.Disc(self.image("late.iso", sectors(gap=3000)))  # behind the big data file, as on the real disc
        self.assertEqual(disc.identify(source)[0], next(iter(disc.EDITIONS)))
        source.file.close()
        source = disc.Disc(plain)
        self.assertEqual(disc.prepare(source, self.folder / "game", plain)["image"], str(plain.resolve()))
        source.file.close()

    def test_other_and_damaged_images_are_refused(self):
        other = disc.Disc(self.image("other.iso", sectors(b"SLES_000.01")))
        with self.assertRaisesRegex(ValueError, "found SLES-00001"):
            disc.identify(other)
        other.file.close()
        with self.assertRaisesRegex(ValueError, "not a disc image the setup can read"):
            disc.Disc(self.image("empty.iso", [bytes(2048)] * 20))
        short = disc.Disc(self.image("short.iso", sectors()[:20]))
        with self.assertRaisesRegex(ValueError, "truncated"):
            disc.identify(short)
        short.file.close()


    def said(self, path):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            disc.report(path)
        self.assertNotIn(self.temp.name, out.getvalue())
        return out.getvalue()

    def test_other_editions_are_refused_by_name(self):
        for serial, kind in ((b"SLPM_652.84", "Japanese"), (b"SCES_509.35", "European"), (b"SCES_501.39", "early build"), (b"SCED_513.05", "demo")):
            source = disc.Disc(self.image("edition.iso", sectors(serial)))
            with self.assertRaisesRegex(ValueError, f"found {serial.decode().replace('_', '-').replace('.', '')}, version 1.01: .*{kind}"):
                disc.identify(source)
            source.file.close()

    def test_the_report_names_the_disc_and_no_sum_is_a_reason_to_refuse(self):
        elf = b"\x7fELF" + bytes(range(96))
        data = sectors(elf=elf)
        volume = bytearray(data[16])
        volume[40:72] = b"MADE_UP_NAME".ljust(32)
        data[16] = bytes(volume)
        path = self.image("game.iso", data)
        said = self.said(path)
        for part in ("volume MADE_UP_NAME", "SCES_509.34;1, version 1.01", hashlib.sha256(elf).hexdigest(), hashlib.sha1(path.read_bytes()).hexdigest(),
                     "not the same bytes as a published image known here. That alone is no fault"):
            self.assertIn(part, said)
        source = disc.Disc(path)
        self.assertEqual(disc.identify(source)[0], "SCES-50934")  # accepted, though neither sum is known
        source.file.close()
        with mock.patch.dict(disc.IMAGES, {hashlib.sha1(path.read_bytes()).hexdigest(): "a test"}):
            self.assertIn("the same bytes as the published image of a test", self.said(path))
        self.assertNotIn("INCOMPLETE", said)
        whole = path.read_bytes()
        path.write_bytes(whole[:-2048 + 50])  # inside the last file
        self.assertIn("INCOMPLETE, 1 of 2 files", self.said(path))
        path.write_bytes(b"no disc at all")
        self.assertIn("Disc report: 14 bytes", self.said(path))

    def test_an_early_build_with_the_right_serial_is_refused(self):
        elf = b"\x7fELF early" + bytes(90)
        source = disc.Disc(self.image("early.iso", sectors(elf=elf)))
        self.assertEqual(disc.identify(source)[0], "SCES-50934")  # an unknown program is no reason
        with mock.patch.dict(disc.EARLY, {hashlib.sha256(elf).hexdigest(): "a test build"}), self.assertRaisesRegex(ValueError, "same serial SCES-50934, but it is a test build"):
            disc.identify(source)
        source.file.close()
        self.assertFalse(set(disc.EARLY) & set(disc.PROGRAMS))

    def test_the_published_images_are_whole_sectors_of_known_editions(self):
        for sum, text in disc.IMAGES.items():
            self.assertRegex(sum, "^[0-9a-f]{40}$")
            serial, size = re.match(r"(\S+) version .* (\d+) bytes", text).groups()
            self.assertTrue(serial in disc.EDITIONS or serial in disc.OTHERS, serial)
            self.assertEqual(int(size) % 2048, 0)

    def test_every_place_that_names_a_serial_knows_the_accepted_editions(self):
        """The setup, the Windows program, the file dialogs, the launcher profile and the README each hold the serials."""
        text = lambda name: (ROOT / name).read_text(encoding="utf-8")
        profile, = json.loads(text("recomplauncher.json"))["inputs"]
        self.assertEqual(sorted(profile["check"]["ids"]), sorted(disc.EDITIONS))
        for serial in disc.EDITIONS:
            program = f"{serial[:4]}_{serial[5:8]}.{serial[8:]}"
            for place, said, wanted in (("the profile's label", profile["label"], serial), ("the profile's check", json.dumps(profile["check"]["iso9660"]), program),
                                        ("Launcher.cs", text("packaging/Launcher.cs"), serial), ("the check in Launcher.cs", text("packaging/Launcher.cs"), re.escape(program)),
                                        ("AppRun", text("packaging/AppRun"), serial), ("the README", text("README.md"), serial)):
                self.assertIn(wanted, said, place)
        self.assertFalse(set(disc.EDITIONS) & set(disc.OTHERS))

    def test_the_setup_describes_a_refused_disc_in_its_log(self):
        path = self.image("other.iso", sectors(b"SLES_000.01"))
        result = subprocess.run([sys.executable, "-B", ROOT / "tools/desktop.py", "--prepare", "--disc", path, "--data-dir", self.folder / "data"], capture_output=True, text=True, stdin=subprocess.DEVNULL)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("wrong-input game Expected WRC II Extreme SCES-50934; found SLES-00001", result.stdout)
        log, = (self.folder / "data/logs").glob("setup-*.log")
        self.assertIn("Disc report: boots cdrom0:.SLES_000.01;1, version 1.01".replace("cdrom0:.", "cdrom0:\\"), log.read_text())
        self.assertNotIn(self.temp.name, log.read_text())


class Program(unittest.TestCase):
    def test_another_version_is_named_and_not_refused(self):
        self.assertRegex(disc.other_version(b"\x7fELF" + bytes(100), {"VER": "9.99"}), r"is version 9.99, program [0-9a-f]{12}. The port was tested with version 1\.00")

    def test_the_first_vector_unit_block_is_found_at_any_address(self):
        load = bytes(4) + b"\0\0\0\x4a", bytes(4) + b"\0\1\7\x4a"
        code = bytes(range(256)) * 8, b"rest" * 14
        block = (code[0] + code[1]).ljust(vu0.SIZE, b"\0")
        digest = hashlib.sha256(block).hexdigest()
        with tempfile.TemporaryDirectory() as temp, mock.patch.dict(vu0.BLOCKS, {digest: ("A_0000", "B_0008")}):
            for before in (0, 24, 70000):  # the lone first code is a trap
                memory = load[0] + bytes(before) + load[0] + code[0] + load[1] + code[1] + bytes(99)
                self.assertEqual(vu0.find(memory), (digest, block))
            file, folder = Path(temp) / "memory.bin", Path(temp) / "vu0"
            file.write_bytes(memory)
            self.assertFalse(vu0.ready(folder))
            self.assertTrue(vu0.cut(file, folder) and vu0.ready(folder))
            for changed in (memory.replace(b"rest", b"Rest", 1), memory[:-160], b""):
                self.assertIsNone(vu0.find(changed))

    def test_vector_programs_are_found_in_the_unpacked_game(self):
        import vectors
        idle, end, jump, call, back, branch = (struct.pack("<II", low, 0x2FF | up) for low, up in (
            (0x8000033C, 0), (0x8000033C, 1 << 30), (0x20 << 25, 0), (0x21 << 25, 0), (0x24 << 25, 0), (0x28 << 25, 0)))
        number = struct.pack("<II", 0x21 << 25, 0x2FF | 1 << 31)  # the lower half is a number, not a call
        code = bytearray(idle * 300)
        for place, one in ((2, end), (10, jump), (20, call), (30, back), (40, branch), (50, number), (299, end)):
            code[place * 8:place * 8 + 8] = one
        first = struct.pack("<I", 0x4A000000) + code[:2048] + bytes(4)  # 256 instructions at most in one command
        second = struct.pack("<I", 0x4A000000 | 44 << 16 | 256) + code[2048:]
        noise = struct.pack("<I", 0x4A000000 | 4 << 16) + bytes(range(1, 33))  # looks like a command, but holds no code
        program = bytes(4) + first + second + bytes(4) + noise + bytes(64)
        self.assertEqual(list(vectors.modules(program)), [(0, bytes(code))])
        found = dict(vectors.images(program))
        self.assertEqual(sorted(found), ["0_0_0000.bin", "0_0_0020.bin", "0_0_0050.bin", "0_0_0060.bin", "0_0_00B0.bin", "0_0_0100.bin"])
        self.assertEqual(set(found.values()), {bytes(code).ljust(16384, b"\0")})
        above = bytes(4) + struct.pack("<I", 0x4A000000 | 10 << 16 | 400) + idle * 10  # not behind the first one: on its own
        self.assertEqual([len(dict(vectors.images(program + above)))], [7])
        above = bytes(4) + struct.pack("<I", 0x4A000000 | 10 << 16 | 300) + idle * 10  # begins where the first one ends: loaded together
        found = dict(vectors.images(program + above))
        self.assertEqual(sorted(found)[6:], ["1_0_0000.bin", "1_0_0020.bin", "1_0_0050.bin", "1_0_0060.bin", "1_0_00B0.bin", "1_0_0100.bin", "1_0_0960.bin"])
        self.assertEqual(found["1_0_0960.bin"], (bytes(code) + idle * 10).ljust(16384, b"\0"))
        self.assertEqual(list(vectors.images(b"")), [])

    def test_a_program_behind_empty_pairs_is_found(self):
        import vectors
        idle, end = (struct.pack("<II", 0x8000033C, 0x2FF | up) for up in (0, 1 << 30))
        work = struct.pack("<II", 0x082F000D, 0x2FF)
        # a stop, the pair that still runs, nine empty ones, the program with its own stop; then a stop with nothing but empty pairs behind it
        code = end + idle * 10 + work + end + idle + work * 2 + end + idle * 5
        self.assertEqual(vectors.starts(0x3B0, code), [0x3B0, 0x3B0 + 2 * 8, 0x3B0 + 11 * 8, 0x3B0 + 14 * 8, 0x3B0 + 18 * 8])

    def test_calls_by_hand_are_found_and_data_swallows_no_module(self):
        import vectors
        idle, end = (struct.pack("<II", 0x8000033C, 0x2FF | up) for up in (0, 1 << 30))
        number = lambda place, up=0, other=0: struct.pack("<II", 8 << 25 | 15 << 16 | other << 11 | place, 0x2FF | up)
        code = bytearray(idle * 60)
        for place, one in ((10, number(13)), (20, number(19)), (22, number(31)), (30, number(33, 1 << 31)), (40, number(43, other=2)), (55, number(62)), (58, end)):
            code[place * 8:place * 8 + 8] = one
        self.assertEqual(vectors.starts(0, bytes(code)), [0, 13 * 8])  # behind it, too far, no instruction, added to a register, outside
        load = struct.pack("<I", 0x4A000000 | len(code) // 8 << 16) + code
        for before in (4, 12, 100):  # data before it that looks like a command for 256 instructions
            data = bytes(4) + struct.pack("<I", 0x4A000000 | 0x2FF) + bytes(before // 8 * 8)
            self.assertEqual(list(vectors.modules(data + bytes(4) + load + bytes(3000))), [(0, bytes(code))])


class Patience(unittest.TestCase):
    """A made-up game on a made-up clock: the setup waits for hours as long as something happens, and gives up after an hour in which nothing does."""
    def setup_with(self, lines, every, stops=None):
        """Compiles 8 programs every EVERY seconds, LINES times; after STOPS times nothing more happens. Returns the seconds that it took."""
        clock = [0.0]

        class Game:
            def __init__(self, command, stream, prepare):
                self.stream, self.begun, self.count, self.prepare, self.returncode = stream, clock[0], 0, prepare, None
                self.say("[vu] prepare " + "\n[vu] prepare ".join(f"a: key {n:016X}" for n in range(lines * 8)) if prepare else
                         f"[ee-live] loaded 2 translated code windows from 2\n[vu-live] loaded {lines * 8} compiled vector programs from 9")

            def say(self, text):
                self.stream.write(text.encode() + b"\n")
                self.stream.flush()

            def poll(self):
                if self.prepare:
                    while self.count < (lines if stops is None else stops) and clock[0] - self.begun >= every * (self.count + 1):
                        self.count += 1
                        self.say("[vu-live +1.0s] 8 new vector programs compiled in 1.0 s (8 with clang)")
                    if self.count < lines:
                        return None
                if self.returncode is None:
                    self.say(f"stopped after {desktop.FRAMES} frames")
                self.returncode = 0
                return 0

        @contextlib.contextmanager
        def started(command, env, stdout, **_):
            yield Game(command, stdout, "PS2_VU_PREPARE" in env)
        shown = io.StringIO()
        with tempfile.TemporaryDirectory() as temp, mock.patch.object(desktop.together, "started", started), mock.patch("time.monotonic", lambda: clock[0]), \
                mock.patch("time.sleep", lambda seconds: clock.__setitem__(0, clock[0] + 50 * seconds)), mock.patch.object(desktop.vectors, "images", lambda memory: []), \
                mock.patch.object(desktop, "environment", lambda *_: {}), contextlib.redirect_stdout(shown):
            try:
                desktop.warm(Path(temp), ["game"], "compiler", b"")
                return clock[0], None, shown.getvalue()
            except RuntimeError as error:
                return clock[0], str(error), shown.getvalue()

    def test_a_slow_computer_may_take_hours(self):
        took, error, shown = self.setup_with(73, 100)
        self.assertIsNone(error)
        self.assertGreater(took, 7200)
        self.assertIn("584 vector programs ready", shown)

    def test_long_pauses_are_allowed_too(self):
        took, error, _ = self.setup_with(3, 3000)
        self.assertEqual((error, took >= 9000), (None, True))

    def test_one_that_stands_still_ends_an_hour_after_its_last_sign(self):
        took, error, _ = self.setup_with(73, 100, stops=20)
        self.assertIn("nothing moved for an hour", error or "")
        self.assertTrue(5600 <= took <= 5800, took)

    def test_no_step_of_the_setup_has_a_limit_for_its_whole_time(self):
        self.assertNotRegex((ROOT / "tools/desktop.py").read_text(encoding="utf-8"), r"timeout=|took more than|took too long")

    def test_a_part_that_writes_is_not_ended(self):  # with real programs and the real clock
        run, chatty = desktop.together.run, "import time\nfor n in range(8): print(n, flush=True); time.sleep(0.5)"
        with tempfile.TemporaryFile() as log:
            run([sys.executable, "-c", chatty], quiet=2.5, stdout=log)
        with tempfile.TemporaryFile() as log, self.assertRaises(subprocess.TimeoutExpired):
            run([sys.executable, "-c", "import time; time.sleep(60)"], quiet=1, stdout=log)


class Player(unittest.TestCase):
    def test_every_launcher_argument_is_known_to_both_entry_points(self):
        options = subprocess.check_output([sys.executable, "-B", ROOT / "tools/desktop.py", "--help"], text=True, stdin=subprocess.DEVNULL)
        windows = (ROOT / "packaging/Launcher.cs").read_text(encoding="utf-8")
        profile = json.loads((ROOT / "recomplauncher.json").read_text(encoding="utf-8"))
        lists = [profile["prepare"]["args"], profile["start"]["args"], *(c["args"] for s in profile["settings"] for c in s["choices"])]
        for flag in {a for args in lists for a in args if a.startswith("--")}:
            self.assertIn(flag, options)
            self.assertIn(flag, windows)

    def test_every_choice_of_the_start_window_is_an_option(self):
        import shlex
        lists = re.findall(r"new StartWindow\.Setting\((.*?)\)[,);]", (ROOT / "packaging/Launcher.cs").read_text(encoding="utf-8"), re.S)
        self.assertEqual(len(lists), 7)
        for setting in lists:
            choices = [(c + "|").split("|")[:2] for c in re.findall(r'"([^"]*)"', setting)[2:]]
            self.assertEqual([options for _, options in choices].count(""), 1, setting)
            self.assertEqual(choices[0][1], "", "the first choice is the one of a new player")
            for name, options in choices:
                with mock.patch.object(sys, "argv", ["desktop.py", "--inspect-disc", "--disc", "nothing.iso", *shlex.split(options)]), contextlib.redirect_stderr(io.StringIO()) as said:
                    try:  # a wrong option ends with 2, a missing image does not
                        code = desktop.main()
                    except SystemExit as end:
                        code = end.code
                    except OSError:
                        code = 1
                self.assertNotEqual(code, 2, f"{name}: {said.getvalue()}")

    def test_icons_are_whole_and_alike(self):
        import icons
        png, ico, icns = ((ROOT / f"packaging/icon.{kind}").read_bytes() for kind in ("png", "ico", "icns"))
        self.assertEqual(icons.check(png, ico, icns)["png"], [512])
        self.assertIn("MIT", (ROOT / "packaging/ICON.md").read_text(encoding="utf-8"))
        other = icns.replace(icons.read_icns(icns)[0][1], icons.read_icns(icns)[0][1][:-1] + b"\0")
        for damaged in (icns[:-1], icns.replace(b"ic07", b"ic08"), other):
            with self.assertRaises(ValueError):
                icons.check(png, ico, damaged)

        def plain(size):  # a grey picture instead of the real one
            chunk = lambda kind, body: struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body))
            return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 2, 0, 0, 0)) +
                    chunk(b"IDAT", zlib.compress((b"\0" + b"\x80" * 3 * size) * size)) + chunk(b"IEND", b""))
        with self.assertRaisesRegex(ValueError, "another picture"):
            icons.check(plain(512), ico, icns)

    def test_support_files_are_found_before_a_large_icon(self):
        import launcher_zip
        inner, outer = io.BytesIO(), io.BytesIO()
        with zipfile.ZipFile(inner, "w") as archive:
            archive.writestr("CMakeLists.txt", "inner")
        with zipfile.ZipFile(outer, "w") as archive:
            archive.writestr("VERSION", "1")
            archive.writestr("runtime.zip", inner.getvalue())
        with tempfile.TemporaryDirectory() as temp:
            program = Path(temp) / "program.exe"
            program.write_bytes(b"MZ" + bytes(5000) + outer.getvalue() + bytes(200000))  # an icon follows the archive
            with launcher_zip.open_zip(program) as archive:
                self.assertEqual(archive.namelist(), ["VERSION", "runtime.zip"])
                self.assertEqual(archive.read("runtime.zip"), inner.getvalue())

    def test_the_setup_counts_the_vector_programs_that_were_made(self):
        """The runner names the places it was asked for and, in brackets, the programs made: the generator leaves some places to the interpreter."""
        runner = ("import os; n = os.environ.get('PS2_VU_PREPARE'); "
                  "print('[vu-live +9.1s] 24 new vector programs compiled in 9.0 s (22 with jump targets; generate 0.4, compile 8.1, link 0.5), switched in\\n"
                  "[vu-live +12.1s] 2 new vector programs compiled in 3.0 s (2 with jump targets; generate 0.1, compile 2.4, link 0.5), switched in' if n else "
                  "'[vu-live +0.0s] loaded %d compiled vector programs from 2 files in vu\\n[ee-live] loaded 3 translated code windows from ee'); "
                  f"print('[ps2run] stopped after {desktop.FRAMES} frames: frame limit reached')")
        for loaded in (24, 26, 22):
            with self.subTest(loaded), tempfile.TemporaryDirectory() as temp, contextlib.redirect_stdout(io.StringIO()) as said:
                command = [sys.executable, "-c", runner % loaded]
                if loaded == 24:
                    desktop.warm(Path(temp), command, "clang++", b"")
                    self.assertIn("24 vector programs ready", said.getvalue())
                else:
                    with self.assertRaisesRegex(RuntimeError, f"24 were compiled, but the next start loaded {loaded}"):
                        desktop.warm(Path(temp), command, "clang++", b"")

    def test_programs_that_cannot_be_prepared_do_not_stop_the_setup(self):
        # A stand-in for the runner: it fails in the long run and passes the short one, or fails there too.
        for short, passes in (("print('[ps2run] stopped after 1 frames: frame limit reached')", True), ("raise SystemExit(1)", False)):
            with tempfile.TemporaryDirectory() as temp, contextlib.redirect_stdout(io.StringIO()) as said:
                command = [sys.executable, "-c", f"import sys\nif sys.argv[sys.argv.index('--frames') + 1] == '1': {short}\nelse: raise SystemExit(1)"]
                if passes:
                    desktop.prepare_programs(Path(temp), command, "clang++", b"")
                    self.assertIn("were not all prepared", said.getvalue())
                else:
                    with self.assertRaisesRegex(RuntimeError, "does not start"):
                        desktop.prepare_programs(Path(temp), command, "clang++", b"")

    def test_an_interrupted_setup_leaves_nothing_that_counts(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            slot, half, whole = (base / (c * 20) for c in "abc")
            for name in ("downloads/tmpxyz/half.zip", "downloads/whole.zip", f"{slot.name}/tmpabc/x", f"{slot.name}/vu/half.so", f"{slot.name}/game/half", f"{slot.name}/ready.json",
                         f"{slot.name}/build/kept.o", f"{half.name}/build/x", f"{whole.name}/ready.json", "linux-tools-1/ready", "SCES-50934-123.iso"):
                (base / name).parent.mkdir(parents=True, exist_ok=True)
                (base / name).write_text("x")
            desktop.sweep(base, slot)
            left = {f.relative_to(base).as_posix() for f in base.rglob("*") if f.is_file()}
            self.assertEqual(left, {"downloads/whole.zip", f"{slot.name}/build/kept.o", f"{whole.name}/ready.json", "linux-tools-1/ready", "SCES-50934-123.iso"})
            desktop.sweep(base, base / ("d" * 20))  # the very first setup has no folder yet

    def test_a_download_shows_progress_and_arrives_whole_or_not_at_all(self):
        with tempfile.TemporaryDirectory() as temp:
            source, cache = Path(temp) / "source", Path(temp) / "cache"
            source.write_bytes(bytes(3_000_000))
            digest = hashlib.sha256(source.read_bytes()).hexdigest()
            with contextlib.redirect_stdout(io.StringIO()) as said:
                self.assertEqual(backend.fetch(cache, "one", source.as_uri(), digest), cache / "one")
                with self.assertRaisesRegex(RuntimeError, "SHA-256"):
                    backend.fetch(cache, "two", source.as_uri(), "0" * 64)
                with self.assertRaisesRegex(RuntimeError, "could not be downloaded"):
                    backend.fetch(cache, "three", (Path(temp) / "missing").as_uri(), digest)
            self.assertIn("Downloading one", said.getvalue())
            self.assertEqual([f.name for f in cache.iterdir()], ["one"])

    def test_the_bar_never_goes_back(self):
        with contextlib.redirect_stdout(io.StringIO()) as said, mock.patch.object(desktop, "_from", 0.0):
            desktop.fetching(0.5, "tools")
            desktop.fetching(1, "tools")
            for part in (0, 0.5, 1):
                desktop.progress(part, "game")
        parts = [float(n) for n in re.findall(r"^progress ([\d.]+) ", said.getvalue(), re.M)]
        self.assertEqual(parts, [0.1, 0.2, 0.2, 0.6, 1.0])

    def test_options_alone_take_the_disc_of_the_last_time(self):
        with tempfile.TemporaryDirectory(prefix="data [test] ") as temp:
            data, image = Path(temp), Path(temp) / "other game.iso"
            image.write_bytes(b"".join(sectors(b"SLES_000.01")))
            start = lambda *more: subprocess.run([sys.executable, "-B", ROOT / "tools/desktop.py", "--data-dir", data, "--scale", "1", *more], capture_output=True, text=True, stdin=subprocess.DEVNULL)
            self.assertIn("no disc image known yet", start("--prepare").stderr)
            (data / "disc.txt").write_text(f"{image}\n")
            self.assertIn("found SLES-00001", start("--prepare").stderr)
            self.assertIn("no disc image known yet", start("--inspect-disc").stderr)
            image.unlink()
            self.assertIn("no disc image known yet", start("--prepare").stderr)

    def test_a_card_that_cannot_be_prepared_does_not_stop_the_setup(self):
        with tempfile.TemporaryDirectory() as temp:
            for command in ([str(Path(temp) / "missing")], [sys.executable, "-c", "raise SystemExit(3)"], [sys.executable, "-c", "print('no card')"]):
                with contextlib.redirect_stdout(io.StringIO()) as out:
                    desktop.warm_card(Path(temp), command, "clang++")
                self.assertIn("was not prepared", out.getvalue())
            lines = ["[cpu] Some Processor: 8 logical processors", "[gpu] Some Card (1.2.3) on Direct3D 12", "[ee] stopped after 2 frames, 5 cycles"]
            with contextlib.redirect_stdout(io.StringIO()) as out:
                desktop.warm_card(Path(temp), [sys.executable, "-c", f"print({chr(10).join(lines)!r})"], "clang++")
            self.assertEqual(out.getvalue().splitlines()[1:], ["Processor: Some Processor: 8 logical processors", "Graphics card: Some Card (1.2.3) on Direct3D 12", "Graphics card ready"])

    def test_no_part_of_the_setup_outlives_it(self):
        part = "import subprocess,sys,time;subprocess.Popen([sys.executable,'-c','import time;time.sleep(60)'],start_new_session=True);print('up',flush=True);time.sleep(60)"
        setup = f"import sys;sys.path.insert(0,{str(ROOT / 'tools')!r});import together;together.run([sys.executable,'-c',{part!r}])"
        with subprocess.Popen([sys.executable, "-c", setup], stdout=subprocess.PIPE, stdin=subprocess.DEVNULL) as process:
            self.assertEqual(process.stdout.readline().strip(), b"up")
            process.kill()  # nothing in the setup can answer to this
            start = time.monotonic()
            process.stdout.read()  # ends when the last program that holds the pipe is gone
            self.assertLess(time.monotonic() - start, 20)
        setup = f"import sys;sys.path.insert(0,{str(ROOT / 'tools')!r});import together\nwith together.started([sys.executable,'-c','raise SystemExit(5)']) as p: p.wait()\nsys.exit(p.returncode+2)"
        self.assertEqual(subprocess.run([sys.executable, "-c", setup]).returncode, 7)

    def test_a_part_that_ends_by_the_broken_pipe_leaves_nothing_either(self):
        part = ("import subprocess,sys,time;subprocess.Popen([sys.executable,'-c','import time;time.sleep(60)'],start_new_session=True,stdout=subprocess.DEVNULL)\n"
                "while True: print('line',flush=True);time.sleep(0.01)")  # as Ninja with a compiler of its own process group
        setup = (f"import subprocess,sys;sys.path.insert(0,{str(ROOT / 'tools')!r});import together\n"
                 f"with together.started([sys.executable,'-c',{part!r}],stdout=subprocess.PIPE) as p:\n for line in p.stdout: print('up',flush=True)")
        with subprocess.Popen([sys.executable, "-c", setup], stdout=subprocess.PIPE, stderr=subprocess.PIPE, stdin=subprocess.DEVNULL) as process:
            self.assertEqual(process.stdout.readline().strip(), b"up")
            process.kill()
            start = time.monotonic()
            process.stderr.read()  # ends when the last program that holds the pipe is gone
            self.assertLess(time.monotonic() - start, 20)

    def test_a_second_start_is_refused_while_the_game_runs(self):
        with tempfile.TemporaryDirectory() as temp:
            setup, data = Path(temp) / "setup", Path(temp)
            code = (f"import sys;sys.path.insert(0,{str(ROOT / 'tools')!r});import desktop,pathlib\nwith desktop.locked(pathlib.Path({str(setup)!r}),pathlib.Path({temp!r})):\n"
                    f" with desktop.playing(pathlib.Path({temp!r}),None): print('up',flush=True);sys.stdin.read()")
            with subprocess.Popen([sys.executable, "-c", code], stdin=subprocess.PIPE, stdout=subprocess.PIPE) as game:
                self.assertEqual(game.stdout.readline().strip(), b"up")
                start = time.monotonic()
                with self.assertRaises(desktop.Running), desktop.locked(setup, data):
                    pass
                with self.assertRaises(desktop.Running), desktop.locked(Path(temp) / "other", data), desktop.playing(data, None):
                    pass
                self.assertLess(time.monotonic() - start, 10)
                game.kill()  # a crash leaves both files behind, but no lock
                game.wait()
            self.assertTrue((data / "game.lock").exists())
            with desktop.locked(setup, data), desktop.playing(data, data / desktop.CARD):
                pass

    def test_a_second_start_waits_for_a_setup(self):
        with tempfile.TemporaryDirectory() as temp, contextlib.redirect_stdout(io.StringIO()) as said:
            code = (f"import sys,time;sys.path.insert(0,{str(ROOT / 'tools')!r});import desktop,pathlib\nwith desktop.locked(pathlib.Path({temp!r}),pathlib.Path({temp!r})):\n"
                    " print('up',flush=True);time.sleep(4)")
            with subprocess.Popen([sys.executable, "-c", code], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE) as other:
                self.assertEqual(other.stdout.readline().strip(), b"up")
                with desktop.locked(Path(temp), Path(temp)):
                    pass
            self.assertEqual(said.getvalue(), "Another start is still at work; waiting for it to end\n")

    def test_a_game_without_its_start_program_still_counts(self):
        with tempfile.TemporaryDirectory() as temp:
            data, card = Path(temp), Path(temp) / desktop.CARD
            lock = Path(f"{card}.lock")
            if os.name == "nt":  # as the runtime does
                import ctypes
                kernel = ctypes.WinDLL("kernel32")
                kernel.CreateFileW.restype, kernel.CloseHandle.argtypes = ctypes.c_void_p, [ctypes.c_void_p]
                game = kernel.CreateFileW(str(lock), 0xC0000000, 0, None, 4, 0x04000080, None)
                self.assertNotIn(game, (None, ctypes.c_void_p(-1).value))
                close = lambda: kernel.CloseHandle(game)
            else:
                game = lock.open("w")
                self.assertTrue(desktop.grab(game))
                close = game.close
            try:
                with self.assertRaises(desktop.Running), desktop.playing(data, card):
                    pass
                with desktop.playing(data, None):  # such a start needs no card
                    pass
            finally:
                close()
            with desktop.playing(data, card):
                pass

    def test_the_package_takes_sources_and_misses_no_include(self):
        import package
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder)
            (source / "runtime").mkdir()
            (source / "tests").mkdir()
            for name, content in (("CMakeLists.txt", ""), ("LICENSE", ""), ("README.md", ""), ("runtime/a.cpp", '#include "b.h"\n#include "far.h"\n'), ("runtime/b.h", ""),
                                  ("runtime/NOTICE", ""), ("runtime/notes.txt", ""), ("tests/check.py", "")):
                (source / name).write_text(content)
            names = [f.relative_to(source).as_posix() for f in package.runtime_files(source)]
            self.assertEqual(names, ["CMakeLists.txt", "LICENSE", "runtime/NOTICE", "runtime/a.cpp", "runtime/b.h"])
            self.assertFalse(any(map(package.wanted, ("tests/check.py", "runtime/../a.cpp", "other/a.cpp", "a.cpp"))))
            (source / "runtime/c.hpp").write_text('#include "table.tab"\n')
            (source / "runtime/table.tab").write_text("")
            with self.assertRaisesRegex(RuntimeError, "runtime/table.tab"):
                package.runtime_files(source)

    def test_the_package_holds_everything_that_the_setup_reads(self):
        import package
        with tempfile.TemporaryDirectory() as temp:
            for name in package.TOOLS:
                (Path(temp) / name).parent.mkdir(parents=True, exist_ok=True)
                (Path(temp) / name).write_bytes((ROOT / name).read_bytes())
            code = "import sys; sys.path.insert(0, 'tools'); import desktop; print(desktop.PAD_LIST.is_file())"
            self.assertEqual(subprocess.check_output([sys.executable, "-B", "-c", code], cwd=temp, text=True, stdin=subprocess.DEVNULL).strip(), "True")

    def test_packaged_scripts_start_with_the_portable_python(self):
        """The Python that Windows players get does not look for modules beside a script; -I does the same here."""
        import package
        scripts = [name for name in package.TOOLS if name.endswith(".py")]
        self.assertIn("tools/build.py", scripts)
        for name in scripts:
            with self.subTest(name):
                result = subprocess.run([sys.executable, "-I", "-B", ROOT / name, "--help"], capture_output=True, text=True, stdin=subprocess.DEVNULL)
                self.assertEqual(result.returncode, 0, result.stderr)

    def test_addresses_are_used_only_with_the_program_they_belong_to(self):
        with tempfile.TemporaryDirectory() as temp:
            slot = Path(temp)
            self.assertNotIn("PS2_LATE_SUN", desktop.environment(slot, "clang++"))
            (slot / "game").mkdir()
            program = slot / "game/SCES_509.34"
            program.write_bytes(b"made-up program")
            self.assertNotIn("PS2_LATE_SUN", desktop.environment(slot, "clang++"))
            with mock.patch.dict(desktop.LATE_SUN, {hashlib.sha256(b"made-up program").hexdigest(): "1,2,3,4"}):
                self.assertEqual(desktop.environment(slot, "clang++")["PS2_LATE_SUN"], "1,2,3,4")
                self.assertEqual(desktop.environment(slot, "clang++", "software")["PS2_LATE_SUN"], "1,2,3,4")
    def test_the_builds_own_files_go_only_if_the_game_runs_without_them(self):
        with tempfile.TemporaryDirectory() as temp:
            slot, revision = Path(temp), "0123456789abcdef"
            built = [slot / n for n in ("generated/a.cpp", "src/runtime/a.cpp", "src-0123456789ab/a.cpp", "build/CMakeFiles/a.o", "build/libps2game.a", "build/.ninja_deps")]
            stay = [slot / n for n in (desktop.RUNNER, "build/SDL2.dll", "build/shaders-dx12/a.bin", "build/mine.cpp", "src-ffff/mine.txt", "vu/a.dll", "game/SCES_509.34")]
            for file in (*built, *stay):
                file.parent.mkdir(parents=True, exist_ok=True)
                file.write_text(file.name)

            def cut():
                raise KeyboardInterrupt  # ended by force in the middle

            def full():
                raise OSError("no space")
            for runs, after in ((lambda: False, built), (full, built), (cut, []), (lambda: not any(f.exists() for f in built), [])):
                with contextlib.suppress(KeyboardInterrupt):
                    self.assertEqual(tidy.build_files(slot, revision, runs), not after)
                self.assertEqual([f for f in built if f.exists()], after)
                self.assertEqual([f for f in stay if not f.exists() or f.read_text() != f.name], [])
            self.assertFalse((slot / "spare").exists() or (slot / "spent").exists())

    def test_only_downloaded_parts_of_the_tools_go(self):
        lines = [line.split("\t") for line in tidy.LIST.read_text().splitlines()]
        names = [line[1] for line in lines if line[0] == "part"]
        self.assertTrue({"cmake", "ninja", "llvm-mingw/bin/clangd.exe", "llvm-mingw/i686-w64-mingw32"} <= set(names))
        for needed in ("clang++.exe", "clang-23.exe", "ld.lld.exe", "libLLVM-23.dll", "libclang-cpp.dll", "x86_64-w64-mingw32-clang++.exe"):
            self.assertNotIn("llvm-mingw/bin/" + needed, names)
        self.assertFalse([n for n in names if "x86_64" in n or "*" in n or ".." in n or n.startswith("/")])

        def tree(root):
            files = {"llvm-mingw/bin/clang++.exe": "keep", "llvm-mingw/bin/clangd.exe": "tool", "llvm-mingw/bin/mine.exe": "keep", "llvm-mingw/python/a.py": "tool", "cmake/bin/cmake.exe": "tool",
                     "cmake/share/a.txt": "tool", "ninja/ninja.exe": "tool", "python/python.exe": "keep"}
            for name, text in files.items():
                (root / "portable" / name).parent.mkdir(parents=True, exist_ok=True)
                (root / "portable" / name).write_text(text)
            for name in ("llvm-mingw", "cmake", "ninja"):
                (root / "portable" / name / ".installed").write_text(name[0] * 64 + "\r\n")
            (root / "downloads").mkdir()
            (root / "downloads/a.zip").write_text("tool")
            return files
        with tempfile.TemporaryDirectory() as temp:
            made = Path(temp) / "list.txt"
            made.write_text("\n".join(["tool\tllvm-mingw\t" + "l" * 64, "part\tllvm-mingw/bin/clangd.exe\t4", "part\tllvm-mingw/python\t1\t" + tidy.listing([("a.py", 4)]),
                                       "tool\tcmake\t" + "c" * 64, "part\tcmake\t2\t" + tidy.listing([("bin/cmake.exe", 4), ("share/a.txt", 4)]),
                                       "tool\tninja\t" + "n" * 64, "part\tninja\t1\t" + tidy.listing([("ninja.exe", 4)]), "download\ta.zip\t4"]) + "\n")

            def go(name, change):
                root = Path(temp) / name
                files = tree(root)
                change(root)
                with mock.patch.object(tidy, "LIST", made):
                    tidy.tools(root / "portable", root / "downloads")
                self.assertFalse((root / "portable/.tidy").exists())
                self.assertEqual([n for n, t in files.items() if t == "keep" and not (root / "portable" / n).exists()], [])
                return root, {n for n, t in files.items() if t == "tool" and (root / "portable" / n).exists()}
            root, left = go("plain", lambda root: None)
            self.assertEqual(left, set())
            self.assertTrue((root / "portable/tidied.txt").is_file() and not (root / "downloads").exists())
            # one file of the player in a folder keeps the folder; another version of a tool is left alone; so is a download of another size
            root, left = go("mine", lambda root: ((root / "portable/cmake/share/mine.txt").write_text("x"), (root / "portable/llvm-mingw/python/mine.py").write_text("x"),
                                                  (root / "portable/ninja/.installed").write_text("other"), (root / "downloads/a.zip").write_text("longer")))
            self.assertEqual(left, {"llvm-mingw/python/a.py", "cmake/bin/cmake.exe", "cmake/share/a.txt", "ninja/ninja.exe"})
            self.assertTrue((root / "downloads/a.zip").exists() and (root / "portable/cmake/share/mine.txt").exists() and not (root / "portable/tidied.txt").exists())

    def test_a_finished_setup_is_cleaned_once_and_asks_for_the_tools_only_to_compile(self):
        """setup() with a made-up build: ready at once, cleaned once, a deleted copy of a raw image made again, and only a changed game needs the tools."""
        with tempfile.TemporaryDirectory() as temp, contextlib.redirect_stdout(io.StringIO()) as said:
            temp = Path(temp).resolve()
            (temp / "disc.bin").write_bytes(b"".join(bytes(24) + data + bytes(280) for data in sectors()))
            slot = temp / "setup/slot"
            (slot / "build").mkdir(parents=True)
            (slot / desktop.RUNNER).write_text("game")
            (slot / "build/build.ninja").write_text("old")
            (slot / "tmplz5xp7ww").mkdir()  # of a clean-up that was ended by force
            (slot / "tmplz5xp7ww/misses.txt").write_text("")
            (slot / "ready.json").write_text(json.dumps({desktop.RUNNER: desktop.digest(slot / desktop.RUNNER)}))
            args = argparse.Namespace(disc=temp / "disc.bin", data_dir=temp, setup_dir=temp / "setup", direct=False, jobs=1, cpu="auto", api="software")
            with mock.patch.object(desktop, "slot_for", lambda *a: (slot, sys.executable)), mock.patch.object(desktop.linux_tools, "use", lambda *a: None), mock.patch.object(desktop, "starts", return_value=True) as starts, \
                    mock.patch.dict(os.environ, {"WRC2_EXTREME_TOOLS": "tidied"}):
                image = desktop.setup(args)[2]
                self.assertEqual(image.read_bytes(), b"".join(sectors()))
                self.assertFalse((slot / "build/build.ninja").exists())
                self.assertEqual(list(slot.glob("tmp*")), [])
                desktop.setup(args)
                self.assertEqual(starts.call_count, 1)
                image.unlink()
                args.direct = True
                self.assertRaisesRegex(RuntimeError, "run --prepare", desktop.setup, args)
                args.direct = False
                desktop.setup(args)
                self.assertTrue(image.is_file())
                (slot / desktop.RUNNER).write_text("changed")
                self.assertRaises(desktop.ToolsGone, desktop.setup, args)
                (temp / "logs").mkdir(exist_ok=True)
                with self.assertRaises(desktop.ToolsGone), desktop.Log(temp / "logs/setup-1.log"):
                    desktop.setup(args)
                self.assertFalse((temp / "logs/setup-1.log").exists())
            self.assertEqual(said.getvalue().count("Deleting what only the setup needed"), 1)

    def test_a_finished_build_moves_with_its_compiler(self):
        said = "clang version {}\nTarget: x86_64-w64-windows-gnu\nInstalledDir: {}/bin\nConfiguration file: {}/bin/x86_64-w64-windows-gnu.cfg\n"

        def slot(number, folder):
            with mock.patch.object(desktop.shutil, "which", return_value=folder + "/bin/clang++"), \
                    mock.patch.object(desktop.subprocess, "check_output", return_value=said.format(number, folder, folder).replace("\n", "\r\n").encode()):
                return desktop.slot_for(Path("base"), b"made up")[0]
        self.assertEqual(slot("23.1.1", "C:/old place"), slot("23.1.1", "D:/new place"))
        self.assertNotEqual(slot("23.1.1", "C:/old place"), slot("23.1.2", "C:/old place"))

    def test_every_file_that_the_workflow_names_is_in_git(self):
        named = set()
        for file in (ROOT / ".github/workflows").glob("*.yml"):
            named |= set(re.findall(r"(?<![\w./\\-])(?:(?:tests|tools|packaging|patches|docs)/[\w./-]*\.\w+|recomplauncher\.json|LICENSE)\b", file.read_text(encoding="utf-8")))
        self.assertTrue({"tools/package.py", "recomplauncher.json"} <= named)
        try:
            known = subprocess.run(["git", "-C", ROOT, "ls-files"], capture_output=True, text=True, check=True, stdin=subprocess.DEVNULL).stdout.splitlines()
        except (OSError, subprocess.CalledProcessError):
            self.skipTest("not a checkout")
        self.assertEqual(sorted(named - set(known)), [])

    def test_a_package_is_compared_with_what_it_was_made_from(self):
        import package
        with tempfile.TemporaryDirectory() as temp:
            one, two = Path(temp) / "one", Path(temp) / "two"
            for folder in (one, two):
                (folder / "usr/share").mkdir(parents=True)
                for name in ("AppRun", "usr/share/a.txt", "usr/share/b.txt"):
                    (folder / name).write_text(name)
                if os.name != "nt":  # Windows asks for a special right to make a link
                    (folder / "link").symlink_to("usr/share/a.txt")
            self.assertEqual(package.different(one, two), [])
            (one / "usr/share/b.txt").write_text("other")
            (two / "usr/more").write_text("")
            expected = ["usr/more", "usr/share/b.txt"]
            if os.name != "nt":
                (one / "link").unlink()
                (one / "link").write_text("AppRun")  # a file in the place of a link
                (two / "AppRun").chmod(0o755)
                expected = ["AppRun", "link", *expected]
            self.assertEqual(package.different(one, two), expected)

    def test_an_interrupted_build_goes_on_with_another_cmake(self):
        import build
        with tempfile.TemporaryDirectory(prefix="build [2] ") as temp:
            temp = Path(temp).resolve()
            folder, source, old, now = temp / "build", temp / "src", temp / "old/cmake", temp / "now/cmake"
            for file in (old, now):
                file.parent.mkdir()
                file.write_text("")

            def left(used, made_from=source, names=("CMakeCache.txt", "a.obj", "build.ninja")):
                shutil.rmtree(folder, ignore_errors=True)
                folder.mkdir()
                for name in names:
                    (folder / name).write_text(f"CMAKE_COMMAND:INTERNAL={used.as_posix()}\nCMAKE_HOME_DIRECTORY:INTERNAL={made_from.as_posix()}\n")
                with mock.patch.object(build.shutil, "which", return_value=str(now)):
                    build.forget_old_places(folder, source)
                return sorted(f.name for f in folder.iterdir()) if folder.exists() else None
            whole = ["CMakeCache.txt", "a.obj", "build.ninja"]
            self.assertEqual(left(now), whole)
            self.assertEqual(left(now.parent / "../now/cmake"), whole)  # another name for the same file
            self.assertEqual(left(old), ["a.obj"])  # still there, but not the one that runs now
            old.unlink()
            self.assertEqual(left(old), ["a.obj"])
            self.assertEqual(left(now, names=whole[:2]), ["a.obj"])  # a compiler check that failed
            self.assertEqual(left(now, names=whole[1:]), ["a.obj", "build.ninja"])
            self.assertIsNone(left(now, temp / "another"))
            build.forget_old_places(folder, source)  # nothing there yet

    def test_little_memory_means_fewer_compile_jobs(self):
        real = desktop.available_memory, desktop.os.cpu_count
        try:
            desktop.os.cpu_count = lambda: 16
            for free, jobs in ((None, 6), (12 << 30, 6), (2 << 30, 4), (100 << 20, 1)):
                desktop.available_memory = lambda: free
                self.assertEqual(desktop.compile_jobs(), jobs)
        finally:
            desktop.available_memory, desktop.os.cpu_count = real
        self.assertGreater(desktop.available_memory(), 100 << 20)  # this system says it, whichever of the three it is

    def test_a_failed_setup_leaves_a_log(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "logs/setup.log"
            with contextlib.redirect_stdout(io.StringIO()) as out, self.assertRaises(RuntimeError):
                with desktop.Log(path):
                    print("a step")
                    raise RuntimeError("a reason")
            text = path.read_text(encoding="utf-8")
            self.assertTrue("a step" in text and "Error: a reason" in text and str(path) in out.getvalue(), text)
            self.assertRegex(text, r"(?m)^  0:00 a step$")
            self.assertRegex(text, r"(?m)^Failed after  0:00$")
            self.assertEqual(out.getvalue().splitlines()[0], "a step")  # the times stand only in the file
            self.assertNotIn(str(Path.home()), text)

    def test_a_refused_second_start_has_its_own_number_and_words(self):
        with tempfile.TemporaryDirectory(prefix="data [test] ") as temp:
            data, image = Path(temp), Path(temp) / "game.iso"
            image.write_bytes(b"".join(sectors()))
            with desktop.locked(data / "cache/setup", data), desktop.playing(data, None):
                second = subprocess.run([sys.executable, "-B", ROOT / "tools/desktop.py", "--direct", "--disc", image, "--data-dir", data], capture_output=True, text=True, timeout=60, stdin=subprocess.DEVNULL)
            self.assertEqual((second.returncode, second.stderr.strip()), (3, "WRC II Extreme: The game is already running. Close it before you start it again."))
            for file, number in (("AppRun", "= 3 ]"), ("Launcher.cs", "code == 3")):
                text = (ROOT / "packaging" / file).read_text(encoding="utf-8")
                self.assertTrue(number in text and "The game is already running. Close it before you start it again." in text, file)

    def test_the_version_stands_in_one_place(self):
        import package
        for name in ("Launcher.cs", "appdata.xml"):
            source, result = (ROOT / "packaging" / name).read_text(encoding="utf-8"), package.stamped(name).decode()
            self.assertTrue("@NUMBER@" in source and package.NEXT not in source, f"{name} has a version of its own")
            self.assertFalse(re.findall("@[A-Z]+@", result), name)
        self.assertTrue((ROOT / f"docs/RELEASE-{package.NEXT}.md").is_file())

        def version(wanted):
            code = "import sys; sys.path.insert(0, 'tools'); import package; print(package.VERSION)"
            return subprocess.run([sys.executable, "-B", "-c", code], cwd=ROOT, env=dict(os.environ, RELEASE_VERSION=wanted), capture_output=True, text=True, stdin=subprocess.DEVNULL)
        self.assertEqual(version("").stdout.strip(), package.NEXT + "-dev")
        self.assertEqual(version(package.NEXT).stdout.strip(), package.NEXT)
        self.assertNotEqual(version("9.9.9").returncode, 0)

    def test_launcher_gets_the_session_log(self):
        """RecompLauncher sends what a program prints with a player's report: the session log has to be in it, the end of a long one too."""
        def printed(chunks, environ, limit=1000):
            out = io.StringIO()
            with tempfile.TemporaryDirectory() as temp, mock.patch.dict(os.environ, environ), contextlib.redirect_stdout(out):
                log = Path(temp) / "session.log"
                with log.open("wb", buffering=0) as stream, desktop.shown(log, every=.02, limit=limit):
                    for chunk in chunks:
                        stream.write(chunk)
                        time.sleep(.06)
            return out.getvalue()
        launcher = {"RECOMPLAUNCHER": "1"}
        self.assertEqual(printed([b"card\n", b"caf\xc3\xa9 \xff\n", b"end\n"], launcher), "card\ncaf? ?\nend\n")
        self.assertEqual(printed([b"card\n", b"end\n"], {"RECOMPLAUNCHER": ""}), "")
        long = printed([b"card\n" + b"a" * 995, b"b" * 5000, b"end\n"], launcher)
        self.assertTrue(long.startswith("card\na") and long.endswith("bbb\nend\n".replace("\nend", "end")) and "[...]" in long, long[-40:])
        self.assertLess(len(long), 1300)
        self.assertTrue(printed([b"c" * 1100], launcher).endswith("c" * 1100))  # only a little over: nothing left out
        with mock.patch("builtins.print", side_effect=BrokenPipeError):
            printed([b"card\n"], launcher)  # the launcher is gone, the game goes on


if __name__ == "__main__":
    unittest.main()
