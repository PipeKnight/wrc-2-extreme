"""Windows only: whoever ends only the start program ends the installer, the setup or the game with it. A game that ends by itself leaves the player's
editor open.

The real packaging/Launcher.cs is compiled with a made-up installer and a made-up python.exe. No game data. After tests/windows_launcher.py of my Battle
Gear 3 port (cef1aaa) and scripts/test_windows_end.py of my R: Racing Evolution port (be22391)."""
import ctypes
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))
from test_tools import sectors

# Started as the setup or the game it starts a second program and waits, or it opens an editor as the game does with keys.ini and ends.
HELPER = r"""
using System; using System.Diagnostics; using System.IO; using System.Reflection; using System.Threading;
static class Helper {
    static void Main(string[] args) {
        string report = Environment.GetEnvironmentVariable("HOLD_REPORT");
        bool second = args.Length == 1 && args[0] == "second", editor = Environment.GetEnvironmentVariable("HOLD_EDITOR") != null;
        if (!second) Process.Start(new ProcessStartInfo(Assembly.GetExecutingAssembly().Location, "second") {UseShellExecute = editor});
        File.WriteAllText(report + (second ? ".2" : ".1"), Process.GetCurrentProcess().Id + "\n");
        if (second || !editor) Thread.Sleep(60000);
        for (int i = 0; i < 200 && !File.Exists(report + ".2"); i++) Thread.Sleep(50);
    }
}"""
INSTALLER = """param($Dir, [switch]$ForApp)
if ($env:HOLD_INSTALLER) { [IO.File]::WriteAllText("$env:HOLD_REPORT.1", "$PID`n"); Start-Sleep 60 }
exit 0
"""


@unittest.skipUnless(os.name == "nt", "needs Windows")
class WindowsEnd(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.folder = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        cls.addClassCleanup(cls.folder.cleanup)
        root = cls.root = Path(cls.folder.name)
        source = (ROOT / "packaging/Launcher.cs").read_bytes()
        (root / "Launcher.cs").write_bytes(source.replace(b"@NUMBER@", b"1.0.0").replace(b"@VERSION@", b"1.0.0"))
        (root / "Helper.cs").write_text(HELPER)
        with zipfile.ZipFile(root / "support.zip", "w") as archive:
            archive.writestr("portable.ps1", INSTALLER)
        (root / "disc.iso").write_bytes(b"".join(sectors()))
        python = root / "data/cache/portable/python/python.exe"
        python.parent.mkdir(parents=True)
        (root / "data/cache/portable/cmake/bin").mkdir(parents=True)
        compiler = Path(os.environ["SystemRoot"]) / "Microsoft.NET/Framework64/v4.0.30319/csc.exe"
        for command in ([f"/out:{python}", "Helper.cs"],
                        ["/r:System.Windows.Forms.dll", "/r:System.IO.Compression.dll", "/r:System.IO.Compression.FileSystem.dll", "/resource:support.zip,Support",
                         "/out:launcher.exe", "Launcher.cs"]):
            subprocess.run([compiler, "/nologo", "/platform:x64", *command], cwd=root, check=True)
        kernel = cls.kernel = ctypes.WinDLL("kernel32")
        kernel.OpenProcess.restype = ctypes.c_void_p
        kernel.WaitForSingleObject.argtypes = kernel.TerminateProcess.argtypes = [ctypes.c_void_p, ctypes.c_uint]
        kernel.CloseHandle.argtypes = [ctypes.c_void_p]

    def start(self, mode, count, **more):
        """Start the program and wait until COUNT others behind it have reported. Returns it and them."""
        report = self.root / f"report{mode}{''.join(more)}"
        program = subprocess.Popen([self.root / "launcher.exe", "--disc", self.root / "disc.iso", "--data-dir", self.root / "data", mode], stdin=subprocess.DEVNULL,
                                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=subprocess.CREATE_NO_WINDOW,
                                   env={**os.environ, "HOLD_REPORT": str(report), **more})
        self.addCleanup(program.wait)
        self.addCleanup(program.kill)
        others, end = {}, time.monotonic() + 60
        while len(others) < count:
            for n in set(range(1, count + 1)) - set(others):
                file = Path(f"{report}.{n}")
                if file.is_file() and file.read_text().endswith("\n"):
                    others[n] = self.kernel.OpenProcess(0x100001, False, int(file.read_text()))  # to wait for it and to end it
                    self.addCleanup(self.kernel.CloseHandle, others[n])
                    self.addCleanup(self.kernel.TerminateProcess, others[n], 1)
            self.assertLess(time.monotonic(), end, f"{len(others)} of {count} programs were started")
            time.sleep(0.05)
        return program, [others[n] for n in sorted(others)]

    def gone(self, process, seconds=5):
        return not process or self.kernel.WaitForSingleObject(process, int(1000 * seconds)) == 0

    def test_nothing_outlives_the_ended_start_program(self):
        for mode, count, more in (("--prepare", 1, {"HOLD_INSTALLER": "1"}), ("--prepare", 2, {}), ("--direct", 2, {})):
            with self.subTest(mode=mode, more=more):
                program, others = self.start(mode, count, **more)
                program.kill()
                program.wait()
                self.assertEqual([self.gone(other) for other in others], [True] * count)

    def test_an_editor_stays_open_after_the_game(self):
        program, (game, editor) = self.start("--direct", 2, HOLD_EDITOR="1")
        self.assertEqual(program.wait(60), 0)
        self.assertTrue(self.gone(game))
        self.assertFalse(self.gone(editor, 2))


if __name__ == "__main__":
    unittest.main()
