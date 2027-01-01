"""Close the packaged setup without warning at every step and start it again: nothing may stay behind that stops or spoils a later start.

usage: check_interrupted.py PROGRAM [--disc IMAGE]      PROGRAM: the EXE, AppRun or the app's program

Without --disc it makes up a disc: the game's serial and a tiny program of our own with forty small vector programs, packed as the game is: a loader
copies it to where it runs. So it needs no game data and runs on any machine; the tools and libraries are downloaded as on a player's computer.
From my port of the first WRC (e7a758f)."""
import argparse
import os
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import threading
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tests")]
import desktop  # noqa: E402
STEPS = [("Reading ", 0.3), ("Unpacking the sources", 0.7), ("Building the translator, 1 of", 0.5), (r"Building the translator, (\d+) of \1$", 2), ("Compiling the game, ", 5),
         (r"progress 0\.1\d Compiling", 0.2), (r"progress 0\.2\d Compiling", 0.2), ("Translating the unpacked game", 0.5), ("Translating the unpacked game", 3),
         ("Adding the first vector unit", 0.1), ("Preparing the vector programs, ", 0.5), ("Checking the vector programs", 0.3), ("Preparing the graphics card", 0.3)]
CLEANING = "Deleting what only the setup needed"  # the game is ready before this step
STEPS += [(CLEANING, 0.1), (CLEANING, 0.6)]
if os.name == "nt":
    STEPS[:0] = [("Downloading build tools, ", 1), ("^  unpacking", 0.5), ("CMake", 0.5)]


def packed(program):
    """A program as the game's: all that the disc shows is a loader, which copies the real one to 0x100000 and starts it."""
    at, size = 0x400000, len(program) + -len(program) % 4
    words = [0x3C080000 | at >> 16, 0x35080100, 0x3C090010, 0x3C0A0010, 0x354A0000 | size,  # from, to, end
             0x8D0B0000, 0x25080004, 0xAD2B0000, 0x25290004, 0x152AFFFB, 0,  # one word after the other
             0x24030064, 0x24040000, 0x0000000C, 0x24030064, 0x24040002, 0x0000000C,  # FlushCache: data, then instructions
             0x3C080010, 0x01000008, 0]
    code = struct.pack(f"<{len(words)}I", *words).ljust(0x100, b"\0") + program.ljust(size, b"\0")
    header = struct.pack("<16sHHIIIIIHHHHHH", b"\x7fELF\x01\x01\x01", 2, 8, 1, at, 52, 0, 0, 52, 32, 1, 0, 0, 0)
    return (header + struct.pack("<8I", 1, 0x100, at, at, len(code), len(code), 7, 0x100)).ljust(0x100, b"\0") + code


def disc():
    from check_package import fixture
    from test_tools import sectors
    program = fixture()[0x100:]  # without its ELF header
    program += bytes((4 - len(program)) % 8)
    for n in range(40):  # upload commands as in a game: three instructions, the second one ends the program
        program += struct.pack("<I6I4x", 0x4A030000, 0x10010000 | n, 0x2FF, 0x8000033C, 0x400002FF, 0x8000033C, 0x2FF)
    return b"".join(sectors(elf=packed(program)))


def left(marker):
    """Programs that still run in the test's folder."""
    if os.name == "nt":
        query = "Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -like '*" + marker + "*' -and $_.Name -ne 'powershell.exe' } | ForEach-Object { $_.Name + ' ' + $_.ProcessId }"
        found = subprocess.run(["powershell", "-NoProfile", "-Command", query], capture_output=True, text=True, stdin=subprocess.DEVNULL).stdout.splitlines()
    else:
        found = subprocess.run(["ps", "-Ao", "pid,args"], capture_output=True, text=True, stdin=subprocess.DEVNULL).stdout.splitlines()
    return [line for line in found if (os.name == "nt" or marker in line) and "check_interrupted" not in line]


def start(command, where=None, wait=0.0, limit=1800):
    """Run it to the end, or kill it WAIT seconds after a line fits WHERE. Returns the exit code, the line that fitted and all lines."""
    began = last = time.monotonic()
    longest, before, hit, bar, lines, faults = (0.0, ""), "start", None, 0.0, [], []
    with subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL) as process:
        late = threading.Timer(limit, process.kill)
        late.start()
        for line in process.stdout:
            line, now = line.rstrip(), time.monotonic()
            lines.append(line)
            if part := re.match(r"progress ([\d.]+) ", line):
                if float(part[1]) < bar:
                    faults.append(f"the bar went back: from {before!r} to {line!r}")
                longest, last, before = max(longest, (now - last, before)), now, line
                bar = float(part[1])
            if where and not hit and re.search(where, line):
                hit = line
                time.sleep(wait)
                process.kill()
                break
        process.wait()
        if not late.is_alive():
            faults.append(f"not finished in {limit} s")
        late.cancel()
    print(f"{where or 'to the end'}: exit {process.returncode}, {time.monotonic() - began:.0f} s, stopped at {hit!r}, longest pause {longest[0]:.0f} s after {longest[1]!r}", flush=True)
    return process.returncode, hit, lines, faults


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("program", type=Path)
    p.add_argument("--disc", type=Path)
    p.add_argument("--downloads", type=Path, help="files to put into the setup's download folder first")
    p.add_argument("--skip", type=int, default=0, help="leave out this many of the first steps")
    a = p.parse_args()
    faults = []
    with tempfile.TemporaryDirectory(prefix="closed [test] ", ignore_cleanup_errors=True) as temp:
        work, marker = Path(temp), Path(temp).name[-8:]
        image = a.disc.resolve() if a.disc else work / "made up.iso"
        if not a.disc:
            image.write_bytes(disc())
        data = work / "player data"
        for file in a.downloads.glob("*.zip") if a.downloads else ():
            (data / "cache/setup/downloads").mkdir(parents=True, exist_ok=True)
            (data / "cache/setup/downloads" / file.name).write_bytes(file.read_bytes())
        command = [str(a.program.resolve()), "--disc", str(image), "--data-dir", str(data)]
        for where, wait in STEPS[a.skip:]:
            for fresh in (False, True):
                code, hit, lines, wrong = start([*command, "--prepare"], where, wait)
                faults += [f"{where}: {w}" for w in wrong]
                if hit or code:
                    break
                # An earlier start had already done this step, so it went through to the end. Once more, from nothing but the downloads.
                for build in data.glob("cache/setup/*"):
                    if re.fullmatch("[0-9a-f]{20}", build.name):
                        shutil.rmtree(build)
            if not hit:
                print("\n".join(lines[-20:]))
                faults.append(f"{where}: this step did not come")
                if code:
                    break
            if hit and not code:  # without a graphics card its step is over at once
                if where not in ("Preparing the graphics card", CLEANING):
                    faults.append(f"{where}: ended before it was closed")
                for ready in data.glob("cache/setup/*/ready.json"):
                    ready.unlink()
            time.sleep(3)
            if still := left(marker):
                faults.append(f"{where}: still running: {still}")
            for ready in data.glob("cache/setup/*/ready.json"):
                # Without a graphics card its step is over at once, and the kill meets the clean-up behind it. Then the game has to be whole.
                if where not in ("Preparing the graphics card", CLEANING) or not desktop.installed(ready.parent):
                    faults.append(f"{where}: an unfinished build counts as ready")
                if where == CLEANING:  # the next start has nothing to build and ends the clean-up, unless the kill came just after its end
                    done = (ready.parent / "tidied.txt").is_file()
                    code, _, lines, wrong = start([*command, "--prepare"])
                    faults += [f"after a clean-up that was closed: {w}" for w in wrong]
                    if code or "Using the verified build" not in lines or (CLEANING in lines) == done or not (ready.parent / "tidied.txt").is_file():
                        faults.append(f"{where}: the next start did not end the clean-up, exit {code}")
                    faults += [f"{where}: left behind: {f.name}" for f in ready.parent.iterdir() if f.name.startswith(("tmp", "spare", "spent"))]
                ready.unlink()  # so that the next start builds again
        code, _, lines, wrong = start([*command, "--prepare"])
        faults += wrong
        if code or not list(data.glob("cache/setup/*/ready.json")):
            print("\n".join(lines[-40:]))
            raise SystemExit(f"The last setup failed with {code}; {faults}")
        code, _, lines, _ = start([*command, "--prepare"])
        if code or "Using the verified build" not in lines:
            faults.append("the finished build was not used again")
        unseen = {"SDL_VIDEODRIVER": "dummy", "SDL_AUDIODRIVER": "dummy"}
        ways = [("without a screen", unseen, ["--api", "software"])]
        if sys.platform == "darwin":  # SDL has no Metal window without a screen; the usual start in a real window is only tried and shown
            ways = [("without a screen", unseen, ["--api", "software", "--presentation", "sdl"]), ("in a window", {"SDL_AUDIODRIVER": "dummy"}, [])]
        for number, (way, extra, options) in enumerate(ways):
            try:
                code = subprocess.run([*command, "--direct", "--frames", "100", *options], env={**os.environ, **extra}, timeout=300).returncode
            except subprocess.TimeoutExpired:
                code = "none, stopped after 300 s"
            print(f"The game {way}: exit {code}", flush=True)
            logs = sorted((data / "logs").glob("*.log"), key=lambda f: f.stat().st_mtime)
            if (code or number) and logs:
                text = logs[-1].read_text(errors="replace").splitlines()
                print("\n".join([line for line in text if line.startswith(("[gpu]", "[gs]", "[window]", "[crash]"))][:15] + (text[-40:] if code else [])), flush=True)
            if code and not number:
                faults.append(f"the game ended with {code}")
        rest = [str(f.relative_to(data)) for f in data.glob("cache/setup/*") if f.name.startswith("tmp")] + [str(f.relative_to(data)) for f in data.glob("cache/setup/*/tmp*")]
        if rest or len([f for f in data.glob("cache/setup/*") if re.fullmatch("[0-9a-f]{20}", f.name)]) != 1:
            faults.append(f"left on the disk: {rest or 'more than one build'}")
    if faults:
        raise SystemExit("FAILED\n" + "\n".join(faults))
    print("Closed at every step, and every later start went on")


if __name__ == "__main__":
    main()
