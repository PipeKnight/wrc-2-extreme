"""Build WRC II Extreme from the player's own disc image and play it: window, controllers, memory card.

The first start (or --prepare) builds the runner, lets the packed game unpack itself in memory, translates it there and compiles the vector programs
that it finds in it, so that they are ready before the player needs them. Later starts verify the files and go straight to the game. It may be closed
at any moment: every download and every unpacked folder gets its final name only when it is whole, what an interrupted setup left is thrown away, and
ready.json, written last, makes a build count."""
import argparse
import contextlib
from contextlib import contextmanager
import ctypes
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))  # an isolated Python does not add it
import backend
from build import EXE, ROOT
import disc as discs
from game import DATA, EDITIONS, LATE_SUN, NAME, TITLE
import linux_tools
import tidy
import together
import vectors
import vu0

CARD = NAME + ".ps2"
FRAMES = 3  # pictures of the unseen starts that prepare the vector programs
COMPILED = r"\] (\d+) new vector programs compiled "
LIB = ".dll" if os.name == "nt" else ".dylib" if sys.platform == "darwin" else ".so"
RUNNER = "build/ps2run" + EXE
PAD_LIST = ROOT / "third_party/gamecontrollerdb/gamecontrollerdb.txt"  # button layouts of controllers that SDL does not know

NEED_TOOLS = 8  # exit code for the Windows program: bring back the tools that tidy.py took away, then start me again


class WrongDisc(ValueError):
    pass


FETCHED = 0.2  # share of the bar for the build tools, when they have to be fetched. The Windows program does that before this one starts
_from = FETCHED if os.environ.get(NAME + "_SETUP_FROM") else 0.0


class ToolsGone(Exception):
    pass


def progress(part, text):
    """RecompLauncher shows these lines during its setup step."""
    print(f"progress {_from + (1 - _from) * part:.2f} {text}", flush=True)


def fetching(part, text):
    global _from
    _from = FETCHED
    print(f"progress {FETCHED * part:.2f} {text}", flush=True)


def digest(path):
    value = hashlib.sha256()
    with path.open("rb") as file:
        while block := file.read(1 << 20):
            value.update(block)
    return value.hexdigest()


class Running(RuntimeError):
    def __init__(self):
        super().__init__("The game is already running. Close it before you start it again.")


def grab(handle):
    """Lock an open file; False if another program holds it. The system gives the lock back when that program ends, however it ends."""
    try:
        if os.name == "nt":
            import msvcrt
            handle.seek(0)
            msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return True
    except OSError:
        return False


def held(path):
    """Whether another program has locked this file."""
    try:
        with path.open("r+b") as handle:
            return not grab(handle)
    except FileNotFoundError:
        return False
    except PermissionError:  # Windows, for the file beside the memory card: the game shares it with nobody
        return True


@contextmanager
def locked(folder, data):
    """One setup at a time; a second start waits for the first, but not for a game."""
    folder.mkdir(parents=True, exist_ok=True)
    with (folder / "setup.lock").open("a+b") as handle:
        start, said = time.monotonic(), False
        while not grab(handle):
            if held(data / "game.lock"):
                raise Running
            if not said and time.monotonic() - start > 2:
                said = True
                print("Another start is still at work; waiting for it to end", flush=True)
            if os.name == "nt" and time.monotonic() - start > 1800:
                raise RuntimeError("Another setup is still running")
            time.sleep(0.5)
        yield


@contextmanager
def playing(data, card):
    """Marks this data folder as in use. A second game would get no memory card, so nothing played there could be saved.
    The refusal and the look at the lock beside the card come from the TOCA Race Driver projects (8f30352)."""
    with (data / "game.lock").open("a+b") as handle:
        for _ in range(10):  # another start may just be looking
            if grab(handle):
                break
            time.sleep(0.1)
        else:
            raise Running
        if card and held(Path(f"{card}.lock")):  # a game whose start program was ended
            raise Running
        yield


class Log:
    """What the setup prints also goes to a file: a launcher may show only that it failed."""
    def __init__(self, path):
        self.path, self.screen, self.began, self.fresh = path, sys.stdout, time.monotonic(), True

    def __enter__(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.file = self.path.open("w", encoding="utf-8", errors="replace")
        self.file.write(f"{TITLE} {version()}, setup, {time.strftime('%Y-%m-%d %H:%M:%S')}\n{system()}\n")
        sys.stdout = self
        return self

    def write(self, text):
        for i, line in enumerate(text.split("\n")):  # in the file every line begins with the minutes and seconds since the start
            if i:
                self.file.write("\n")
                self.fresh = True
            if line and self.fresh:
                self.file.write(self.time() + " ")
                self.fresh = False
            self.file.write(line)
        self.file.flush()
        return self.screen.write(text)

    def time(self):
        minutes, seconds = divmod(int(time.monotonic() - self.began), 60)
        return f"{minutes:3}:{seconds:02}"

    def flush(self):
        self.screen.flush()

    def __exit__(self, kind, error, trace):
        sys.stdout = self.screen
        if isinstance(error, ToolsGone):
            self.file.close()
            self.path.unlink()  # nothing failed; the setup begins once more
            return
        if error:
            self.file.write(f"Error: {error}\n")
        self.file.write(f"{'Failed' if error else 'Finished'} after{self.time()}\n")
        self.file.close()
        if error:
            print(f"Setup log: {self.path}", flush=True)


def version():
    file = ROOT / "VERSION"
    return file.read_text().strip() if file.is_file() else "source"


def system():
    """The system, processor count and memory, for the setup log. Nothing that names the player."""
    try:
        name = re.search(r'^PRETTY_NAME="?([^"\n]*)', Path("/etc/os-release").read_text(), re.M)[1]
    except (OSError, TypeError):
        name = platform.platform()
    free = available_memory()
    return f"{name}, {platform.machine()}, {os.cpu_count()} processors" + (f", {free >> 20} MB of memory free" if free else "")


def available_memory():
    """Bytes that new programs can use, or None if the system does not say."""
    try:
        if os.name == "nt":  # MEMORYSTATUSEX: 64 bytes, its own size first; the third number is the free memory
            state = (ctypes.c_uint64 * 8)(64)
            return state[2] if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(state)) else None
        if sys.platform == "darwin":
            text = subprocess.check_output(["vm_stat"], stdin=subprocess.DEVNULL, text=True)
            return int(re.search(r"page size of (\d+)", text)[1]) * sum(int(n) for n in re.findall(r"^Pages (?:free|inactive|speculative): +(\d+)", text, re.M)) or None
        return int(re.search(r"^MemAvailable:\s*(\d+) kB", Path("/proc/meminfo").read_text(), re.M)[1]) << 10
    except (OSError, TypeError, ValueError, subprocess.SubprocessError):
        return None


def compile_jobs():
    """Six at most. The largest compiler process seen took 350 MB, so each gets 512 MB of the free memory."""
    free = available_memory()
    return max(1, min(6, os.cpu_count() or 1, free // (512 << 20) if free else 6))


def installed(slot):
    try:
        receipt = json.loads((slot / "ready.json").read_text())
        return RUNNER in receipt and all(digest(slot / name) == value for name, value in receipt.items())
    except (OSError, ValueError, AttributeError):
        return False


def environment(slot, compiler, api="auto"):
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("PS2_")}
    # The game's code is translated from memory, optimised at once (no quick first version), and code met only once is interpreted.
    # Without PS2_VU_DEFER_XGKICK shapes are stretched across the picture. PS2_LANGUAGE is WRC 3's setting.
    env.update(PS2_EE_LIVE=str(slot / "ee"), PS2_EE_LIVE_QUICK="off", PS2_EE_LIVE_REPEATED_INTERPRET="1", PS2_LANGUAGE="1",
               PS2_VU_LIVE=str(slot / "vu"), PS2_VU_LIVE_DRAIN="1", PS2_VU_DEFER_XGKICK="1", PS2_VU_CXX=str(compiler),
               PS2_WHEEL_FFB="off", PS2_WINDOW_TITLE=TITLE, PS2_NO_LOG_COPY="1")
    # Addresses in the program, so only for the ones they were found in. The setup and the game need the same setting: the translation depends on it.
    if sun := next((LATE_SUN[sum] for f in sorted((slot / "game").glob("S*_*.*")) if (sum := digest(f)) in LATE_SUN), None):
        env["PS2_LATE_SUN"] = sun
    if api == "software":
        env["PS2_GS"] = "cpu"
    elif api != "auto":
        env["PS2_GPU_BACKEND"] = api
    return env


def unpack(slot, command, compiler, jobs):
    """Start the game for a second without a window. It unpacks itself; the runner translates it, which takes minutes, and writes the
    memory out, where tools/vu0.py finds the programs of the first vector unit. Returns the memory: tools/vectors.py finds those of the second unit in it."""
    (slot / "ee").mkdir(parents=True, exist_ok=True)
    log = slot / "unpack.log"
    with tempfile.TemporaryDirectory(dir=slot) as temp:
        env = environment(slot, compiler, "software")
        env.update(PS2_EE_LIVE_JOBS=str(jobs), PS2_VU_INTERPRET="1", PS2_TEST_DRAW_EVERY="1000", PS2_DUMP=str(Path(temp) / "memory.bin"))
        with log.open("wb") as stream, together.started(
                [*command, "--game-dir", temp, "--quick-dir", temp, "--no-record", "--misses", Path(temp) / "misses.txt", "--rtc", "17000",
                 "--frames", str(vu0.FRAMES)], env=env, stdout=stream, stderr=subprocess.STDOUT) as game:
            alive, shown = together.Alive(3600), 0
            while game.poll() is None:
                time.sleep(0.5)
                files = [f.suffix for f in (slot / "ee").glob("work-*/src/*")]
                done, total = files.count(".o"), files.count(".cpp")
                if not alive(log.stat().st_size, done, total):
                    raise RuntimeError(f"Translating the game stands still, nothing moved for an hour; see {log}")
                if total > 20 and shown + 5 <= done <= total:
                    shown = done
                    progress(0.33 + 0.27 * done / total, f"Translating the unpacked game, {done} of {total}")
        text = log.read_text(errors="replace")
        if game.returncode or f"stopped after {vu0.FRAMES} frames" not in text or not list((slot / "ee").glob("*" + LIB)):
            raise RuntimeError(f"The game could not be translated; see {log}")
        memory = Path(temp) / "memory.bin"
        if not vu0.cut(memory, slot / "game/vu0"):
            print("This version of the game has other programs for the first vector unit. They are interpreted, which is slower", flush=True)
        return memory.read_bytes()


def warm(slot, command, compiler, memory, jobs=2):
    """Compile every vector program that lies in the unpacked game. The game only starts; it draws nothing, so no graphics card is needed."""
    (slot / "vu").mkdir(exist_ok=True)
    env = environment(slot, compiler, "software")
    env.update(PS2_TEST_DRAW_EVERY="1000", PS2_VU_LIVE_PRIORITY="normal", PS2_VU_LIVE_JOBS=str(jobs), PS2_VU_LIVE_CHUNK="8", PS2_VU_LIVE_FIRST_CHUNK="8")
    made = 0
    for name, start in (("prepare", 0.75), ("reload", 0.98)):
        progress(start, "Checking the vector programs" if name == "reload" else "Preparing the vector programs")
        with tempfile.TemporaryDirectory(dir=slot) as temp:
            env.pop("PS2_VU_PREPARE", None)
            if name == "prepare":
                folder = Path(temp) / "programs"
                folder.mkdir()
                for file, image in vectors.images(memory):
                    (folder / file).write_bytes(image)
                env.update(PS2_VU_PREPARE=str(folder), PS2_VU_PREPARE_SAY="1")
            log = slot / f"warm-{name}.log"
            with log.open("wb") as stream, together.started(
                    [*command, "--game-dir", temp, "--quick-dir", temp, "--no-record", "--misses", Path(temp) / "misses.txt", "--rtc", "17000", "--frames", str(FRAMES)],
                    env=env, stdout=stream, stderr=subprocess.STDOUT) as game:
                alive, shown = together.Alive(3600), 0
                while game.poll() is None:
                    time.sleep(0.5)
                    said = log.read_text(errors="replace")
                    if not alive(len(said)):  # a line for every few programs; these starts are over before the first picture
                        raise RuntimeError(f"nothing moved for an hour; see {log}")
                    total = len(set(re.findall(r"^\[vu\] prepare .* key (\w+)$", said, re.M)))  # different images can hold the same program
                    done = sum(int(n) for n in re.findall(COMPILED, said))
                    if shown < done <= total:
                        shown = done
                        progress(start + 0.22 * done / total, f"Preparing the vector programs, {done} of {total}")
            missed = (Path(temp) / "misses.txt").exists()
        text = log.read_text(errors="replace")
        if game.returncode or missed or f"stopped after {FRAMES} frames" not in text:
            raise RuntimeError(f"the game stopped early; see {log}")
        if "did not finish compiling" in text or "building failed" in text:
            raise RuntimeError(f"one could not be compiled; see {log}")
        made += sum(int(n) for n in re.findall(COMPILED.replace("(", "(?:") + r"in [\d.]+ s \((\d+) with", text))
    if not re.search(r"\] loaded \d+ translated code windows from ", text) or "translating it now" in text:
        raise RuntimeError(f"the translated game was not used again; see {log}")
    loaded = re.search(r"\] loaded (\d+) compiled vector programs from ", text)
    if not made or not loaded or int(loaded[1]) != made:
        raise RuntimeError(f"{made} were compiled, but the next start loaded {loaded[1] if loaded else 'none'}")
    print(f"{made} vector programs ready", flush=True)


def starts(slot, command, compiler):
    """Whether the built game runs at all: one picture with the software renderer."""
    log = slot / "warm-start.log"
    try:
        with tempfile.TemporaryDirectory(dir=slot, ignore_cleanup_errors=True) as temp, log.open("wb") as stream:
            together.run([*command, "--game-dir", temp, "--quick-dir", temp, "--no-record", "--misses", Path(temp) / "misses.txt", "--frames", "1"],
                         env=environment(slot, compiler, "software"), stdout=stream, stderr=subprocess.STDOUT, quiet=600)
    except (OSError, subprocess.SubprocessError):
        return False
    return "stopped after 1 frames" in log.read_text(errors="replace")


def prepare_programs(slot, command, compiler, memory, jobs=2):
    """warm(), but a slow or busy computer may not finish it. The game compiles what is missing while it runs, so the setup goes on and says so.
    Only a game that does not start at all stops it. What was finished stays: a library gets its name when it is complete."""
    try:
        warm(slot, command, compiler, memory, jobs)
    except (RuntimeError, OSError, subprocess.SubprocessError) as error:
        if not starts(slot, command, compiler):
            raise RuntimeError(f"The game was built, but it does not start; see {slot / 'warm-start.log'}")
        print(f"The vector programs were not all prepared: {error}. The game compiles the rest while you play and can stutter then", flush=True)


def warm_card(slot, command, compiler, api="auto"):
    """Let the graphics driver compile the game's shaders now. Otherwise it does so while the player waits for the first picture. The driver keeps them
    for later starts, if it has a cache; NVIDIA's on Linux keeps them apart by DISPLAY, so the environment stays as it is. Never a reason to fail."""
    progress(0.99, "Preparing the graphics card")
    env = environment(slot, compiler, api)
    env.update(SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy", PS2_NO_SDL_PICTURE="1",  # no window, but the card draws
               PS2_PREWARM_STANDARD="1")  # every resolution now; the game itself builds only the chosen one before its first picture
    if sys.platform == "darwin":
        env["PS2_SDL_RENDERER"] = "1"  # SDL has no Metal window without a screen; the card's programs are made all the same
    log, card = slot / "warm-card.log", None
    try:
        with tempfile.TemporaryDirectory(dir=slot, ignore_cleanup_errors=True) as temp, log.open("wb") as stream:
            together.run([*command, "--game-dir", temp, "--quick-dir", temp, "--no-record", "--misses", Path(temp) / "misses.txt", "--window",
                            "--frames", "2"], env=env, stdout=stream, stderr=subprocess.STDOUT, quiet=600)
        text = log.read_text(errors="replace")
        if "using the software renderer" in text:
            api = "Metal" if sys.platform == "darwin" else "Direct3D 12 or Vulkan" if os.name == "nt" else "Vulkan"
            print(f"No graphics card with {api} could be used. The processor will draw the picture, which is usually too slow to play", flush=True)
            return
        card = re.search(r"^\[gpu\] (.* on (?:Vulkan|Direct3D 12|Metal))$", text, re.M)
        ready = "stopped after 2 frames" in text and card and "FAILED" not in text
        if processor := re.search(r"^\[cpu\] (.*)", text, re.M):
            print(f"Processor: {processor[1].strip()}", flush=True)
        if card:
            print(f"Graphics card: {card[1]}", flush=True)
    except (OSError, subprocess.SubprocessError):
        ready = False
    print("Graphics card ready" if ready else f"The graphics card was not prepared, so the first start can take longer; see {log}", flush=True)


def clean(args, slot, command, compiler):
    """Once for every finished setup. The game is ready already and stays so, whatever happens here."""
    note = slot / "tidied.txt"
    if note.exists():
        return
    print("Deleting what only the setup needed", flush=True)
    for old in slot.glob("tmp*"):  # an earlier clean-up was ended by force; whoever comes here holds the lock, so nobody uses them
        shutil.rmtree(old, ignore_errors=True)
    gone = tidy.build_files(slot, backend.revision(), lambda: starts(slot, command, compiler))
    if not gone:
        print("The files of the build stay, because the game did not start without them", flush=True)
    portable = args.data_dir / "cache/portable"
    if os.name == "nt" and Path(compiler).resolve().is_relative_to(portable):  # the tools of the start program, not a compiler of the system
        tidy.tools(portable, args.setup_dir / "downloads")
    try:
        note.write_text("done\n" if gone else "the files of the build are needed\n")
    except OSError:
        pass  # a full disk; the next start tries again


def runner_command(slot, info, image):
    return [str(slot / RUNNER), str(slot / "game" / info["program"]), "--disc", str(image), info["video"]]


def compile_game(args, slot, base, start, share):
    """tools/build.py, with its lines turned into progress."""
    with together.started([sys.executable, "-I", "-X", "utf8", "-B", ROOT / "tools/build.py", "--work", slot, "--downloads", base / "downloads", "--jobs", str(args.jobs),
                           "--cpu", args.cpu], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace") as build:
        tools, shown, translated = 0.0, 0.0, False
        for line in build.stdout:
            translated |= line.startswith("Translated")
            step = re.match(r"\[(\d+)/(\d+)\] (?!Re-)", line)  # not "Re-running CMake", after which Ninja counts anew
            if line.startswith("Downloading "):
                progress(start if translated else start - 0.02, line.strip())
            elif not step:
                print(line, end="", flush=True)
            elif not translated:
                tools = max(tools, int(step[1]) / int(step[2]))  # the bar never goes back
                progress(start - 0.02 + 0.02 * tools, f"Building the translator, {step[1]} of {step[2]}")
            elif int(step[1]) / int(step[2]) >= shown + 0.01:
                shown = int(step[1]) / int(step[2])
                progress(start + share * shown, f"Compiling the game, {step[1]} of {step[2]}")
        build.wait()  # its output ends a moment before it does; leaving the block then would end it by force
    if build.returncode:
        raise RuntimeError("The game could not be built; the messages above say why")


def sweep(base, slot):
    """Throw away what an interrupted setup left: temporary folders, half-written libraries, and other builds that never became ready."""
    (slot / "ready.json").unlink(missing_ok=True)
    left = [*(base / "downloads").glob("tmp*"), *slot.glob("tmp*"), *(slot / name for name in ("vu", "ee", "game", "generated.new", "tidied.txt", "spare", "spent")),
            *(f for f in base.iterdir() if f != slot and re.fullmatch("[0-9a-f]{20}", f.name) and not (f / "ready.json").exists())]
    for path in left:
        if path.is_dir() and not path.is_symlink():
            shutil.rmtree(path, ignore_errors=True)
        else:
            path.unlink(missing_ok=True)


def slot_for(base, elf):
    """The folder of the build that belongs to this game, this version and this compiler; None without a compiler."""
    compiler = shutil.which(os.environ.get("CXX", "clang++"))
    if not compiler:
        return None, None
    key = hashlib.sha256(elf)
    key.update(backend.revision().encode())
    said = subprocess.check_output([compiler, "--version"], stdin=subprocess.DEVNULL)
    # without the lines that name the compiler's own folder: moved together with it, a finished build stays valid
    key.update(b"\n".join(line.strip() for line in said.splitlines() if not line.startswith((b"InstalledDir:", b"Configuration file:"))))
    for name in ("build.py", "disc.py", "desktop.py", "game.py", "linux_tools.py", "vectors.py", "vu0.py"):
        key.update((ROOT / "tools" / name).read_bytes())
    return base / key.hexdigest()[:20], compiler


def setup(args):
    base = args.setup_dir
    try:
        source = discs.Disc(args.disc)
        serial, program, elf, fields = discs.identify(source)
    except ValueError as error:
        discs.report(args.disc)  # the log says which disc it was
        raise WrongDisc(error)
    if sys.platform == "linux":
        linux_tools.use(base)
    slot, compiler = slot_for(base, elf)
    info = {"program": program, "video": EDITIONS[serial]}
    image = args.disc
    if source.stride != 2048:  # raw CD sectors: kept once as a plain image, whatever the build
        image = base / f"{serial}-{hashlib.sha256(source.volume + elf).hexdigest()[:12]}.iso"
    if slot and installed(slot):
        if not image.is_file() and not args.direct:  # the plain copy of a raw image was deleted; nothing has to be compiled for that
            progress(0.03, "Converting the disc image")
            discs.prepare(source, slot / "game", args.disc, image)
        if image.is_file():
            print("Using the verified build", flush=True)
            if not args.direct:
                clean(args, slot, runner_command(slot, info, image), compiler)
            return slot, info, image, compiler
    if args.direct:
        raise RuntimeError("The game is not prepared yet, or its files changed; run --prepare")
    if os.environ.get("WRC2_EXTREME_TOOLS") == "tidied":
        raise ToolsGone
    if sys.platform == "linux":
        linux_tools.provide(base, fetching)
        slot, compiler = slot_for(base, elf)
    elif missing := [name for name, tool in (("Clang (clang++)", compiler), ("CMake", shutil.which("cmake")), ("Ninja", shutil.which("ninja"))) if not tool]:
        raise RuntimeError(f"This system lacks {', '.join(missing)}. The setup needs them to compile the game; the README says how to install them")
    progress(0.03, f"Reading {TITLE} {serial}")
    print(f"Accepted: {TITLE} {serial}, boot program {program}", flush=True)
    discs.report(args.disc)
    if note := discs.other_version(elf, fields):
        print(note, flush=True)
    sweep(base, slot)
    discs.prepare(source, slot / "game", args.disc, image)
    progress(0.04, "Unpacking the sources")
    compile_game(args, slot, base, 0.06, 0.26)
    command = runner_command(slot, info, image)
    progress(0.33, "Translating the unpacked game; this takes several minutes")
    memory = unpack(slot, command, compiler, args.jobs)
    progress(0.61, "Adding the first vector unit's programs")
    compile_game(args, slot, base, 0.64, 0.08)
    prepare_programs(slot, command, compiler, memory, args.jobs)
    if args.api != "software":
        warm_card(slot, command, compiler, args.api)
    files = [slot / RUNNER, slot / "game" / program, *(slot / "build").glob("*.dll"), *(slot / "vu").glob("*" + LIB), *(slot / "ee").glob("*" + LIB),
             *(slot / "ee").glob("*.mark")]
    part = slot / "ready.part"
    part.write_text(json.dumps({f.relative_to(slot).as_posix(): digest(f) for f in files}, indent=2))
    part.replace(slot / "ready.json")
    for old in base.glob("*/ready.json"):  # an update leaves the former build unused
        if old.parent != slot and re.fullmatch("[0-9a-f]{20}", old.parent.name):
            shutil.rmtree(old.parent, ignore_errors=True)
    clean(args, slot, command, compiler)
    return slot, info, image, compiler


@contextmanager
def shown(log, every=2.0, limit=256 * 1024):
    """Under RecompLauncher the session log also goes to the output that the launcher keeps, so that a player's report always holds it.
    At most `limit` bytes as they come, then the last quarter of that at the end. On its own the program prints only the file's name."""
    if not os.environ.get("RECOMPLAUNCHER"):
        yield
        return
    done, sent = threading.Event(), 0

    def copy():
        nonlocal sent
        with log.open("rb") as file:
            while True:
                last = done.wait(every)
                file.seek(sent)
                text = file.read(limit - sent)
                sent += len(text)
                if last and file.seek(0, os.SEEK_END) > sent:
                    start = max(sent, file.tell() - limit // 4)
                    file.seek(start)
                    text += (b"\n[...]\n" if start > sent else b"") + file.read()
                if text:
                    print(text.decode("utf-8", "replace").encode("ascii", "replace").decode(), end="", flush=True)  # any code page takes that
                if last:
                    return

    def quietly():  # the launcher may close its end; the game goes on
        with contextlib.suppress(OSError, ValueError):
            copy()
    thread = threading.Thread(target=quietly, daemon=True)
    thread.start()
    try:
        yield
    finally:
        done.set()
        thread.join(10)


def play(args, slot, info, image, compiler):
    data = args.data_dir
    (data / "logs").mkdir(parents=True, exist_ok=True)
    env = environment(slot, compiler, args.api)
    env.update(PS2_KEYS=str(data / "keys.ini"), PS2_PAD_PROFILE=args.controls, PS2_PAD_LIST=str(PAD_LIST),
               PS2_PAD_PEDAL_STICK="40")  # Cross and Square are switches here; the right stick is a pedal from about 40 of 127 on
    if args.size:
        env["PS2_WINDOW_SIZE"] = args.size
    if args.presentation == "sdl":
        env["PS2_SDL_RENDERER"] = "1"
    if args.picture:
        env.update(PS2_PICTURE_FORMAT=args.picture, PS2_PICTURE_FORMAT_KEEP="1" if args.remember_picture else "0")
    if args.vsync:
        env.update(PS2_PRESENT_MODE="fifo" if args.vsync == "on" else "immediate", SDL_RENDER_VSYNC="1" if args.vsync == "on" else "0")
    if args.helper_threads:  # together: the second one alone was slower in Rumble Racing on two cores
        env.update(dict.fromkeys(("PS2_TILE_THREAD", "PS2_GPU_SUBMIT_THREAD"), "1" if args.helper_threads == "on" else "0"))
    if args.scale == "low-spec":
        env.update(PS2_AUTO_SCALE="0", PS2_SCALE="1", PS2_NO_VU_THREAD="1", PS2_HW_CHECK_THREADS="0", PS2_VU_LIVE_JOBS="1")
    elif args.scale:
        env.update(PS2_SCALE="2" if args.scale == "auto" else args.scale, PS2_AUTO_SCALE="1" if args.scale == "auto" else "0")
    command = [*runner_command(slot, info, image), "--game-dir", str(data), "--quick-dir", str(data),
               "--fullscreen" if args.fullscreen else "--window"]
    if not args.no_card:
        command += ["--memcard", str(data / CARD)]
    if args.frames:
        command += ["--frames", str(args.frames), "--no-record"]
    log = data / "logs" / (time.strftime("%Y%m%d-%H%M%S") + f"-{os.getpid()}.log")
    print(f"Session log: {log}", flush=True)
    with playing(data, None if args.no_card else data / CARD), log.open("wb") as stream, shown(log):
        code = subprocess.run(command, env=env, cwd=data, stdin=subprocess.DEVNULL, stdout=stream, stderr=subprocess.STDOUT).returncode
    together.let_go()
    if code:
        raise RuntimeError(f"The game ended with an error ({code}); see {log}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--disc", type=Path, help="your disc image (.iso); default: the one of the last start without options")
    p.add_argument("--data-dir", type=Path, default=Path(os.environ.get(DATA, ROOT / "local/player")), help="memory card, keys, quick saves, logs")
    p.add_argument("--setup-dir", type=Path, help="the compiled game; default: cache/setup in the data folder")
    mode = p.add_mutually_exclusive_group()
    mode.add_argument("--inspect-disc", action="store_true", help="only check the disc image")
    mode.add_argument("--prepare", action="store_true", help="set the game up without starting it")
    mode.add_argument("--direct", action="store_true", help="start a prepared game; never build")
    p.add_argument("--jobs", type=int, default=compile_jobs(), help="compile jobs at the same time")
    p.add_argument("--cpu", choices=("auto", "avx2", "sse4.1", "sse2"), default="auto")
    p.add_argument("--api", choices=("auto", "vulkan", "dx12", "software"), default="auto")
    p.add_argument("--presentation", choices=("standard", "sdl"), default="standard")
    p.add_argument("--controls", choices=("classic", "racing-triggers", "wheel"), default="classic")
    p.add_argument("--scale", choices=("auto", "1", "2", "3", "4", "low-spec"), help="default: the choice in the F1 menu")
    p.add_argument("--size", metavar="WIDTHxHEIGHT")
    p.add_argument("--fullscreen", action="store_true")
    p.add_argument("--vsync", choices=("on", "off"))
    p.add_argument("--helper-threads", choices=("on", "off"), help="two more threads share the work of drawing; usually only on Linux")
    picture = p.add_mutually_exclusive_group()  # without one the choice in the F1 menu counts, 4:3 at first
    for option, word in (("--original-aspect", "4:3"), ("--widescreen", "16:9"), ("--wide-camera", "wide")):
        picture.add_argument(option, dest="picture", action="store_const", const=word)
    p.add_argument("--remember-picture", action="store_true", help="keep this picture format, as if it were chosen in the F1 menu")
    p.add_argument("--no-card", action="store_true")
    p.add_argument("--frames", type=int, help="stop after this many frames")
    args = p.parse_args()
    size = re.fullmatch(r"(\d{3,4})x(\d{3,4})", args.size) if args.size else None
    if args.size and not (size and 320 <= int(size[1]) <= 7680 and 240 <= int(size[2]) <= 4320):
        p.error("--size takes a window size such as 1280x960")
    if args.jobs < 1 or (args.frames is not None and args.frames < 1):
        p.error("--jobs and --frames take positive numbers")
    if not args.disc and not args.inspect_disc:  # AppRun and the Windows program write down the image that the player chose
        with contextlib.suppress(OSError, ValueError):
            remembered = Path((args.data_dir / "disc.txt").read_text(encoding="utf-8").strip())
            args.disc = remembered if remembered.is_file() else None
    if not args.disc:
        p.error("no disc image known yet: add --disc IMAGE, or start once without options and choose it")
    args.disc = args.disc.resolve(strict=True)
    if args.inspect_disc:
        print(discs.identify(discs.Disc(args.disc))[0])
        return
    args.data_dir = args.data_dir.resolve()
    args.setup_dir = (args.setup_dir or args.data_dir / "cache/setup").resolve()
    if os.name != "nt" and DATA in os.environ and "--data-dir" not in sys.argv:  # on Windows the start program has said it
        print(f"The game's files are in {args.data_dir}", flush=True)
    with locked(args.setup_dir, args.data_dir):
        if args.direct:
            ready = setup(args)
        else:
            with Log(args.data_dir / "logs" / time.strftime("setup-%Y%m%d-%H%M%S.log")):
                ready = setup(args)
        if not args.prepare:
            play(args, *ready)


if __name__ == "__main__":
    try:
        main()
    except ToolsGone:
        sys.exit(NEED_TOOLS)
    except WrongDisc as error:
        if "--prepare" in sys.argv:
            print(f"wrong-input game {error}", flush=True)
        sys.exit(f"{TITLE}: Error: {error}")
    except Running as error:
        print(f"{TITLE}: {error}", file=sys.stderr)
        sys.exit(3)  # both start programs know this number
    except (RuntimeError, ValueError, OSError, subprocess.SubprocessError) as error:
        sys.exit(f"{TITLE}: Error: {error}")
