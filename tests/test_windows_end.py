"""Windows only: whoever ends only the EXE ends the installer, the setup or the game with it. A game that ends by itself leaves the player's editor open.

The real packaging/Launcher.cs is compiled with made-up support files and a made-up python.exe. No game data. After scripts/test_windows_end.py of my
R: Racing Evolution port (be22391) and tests/windows_launcher.py of my Battle Gear 3 port (cef1aaa), taken from my port of the first WRC (92a5148)."""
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
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tests")]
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
INSTALLER = 'param($Dir, [switch]$ForApp)\nif ($env:HOLD_INSTALLER) { Set-Content -LiteralPath "$env:HOLD_INSTALLER.1" $PID; Start-Sleep 60 }\nexit 0\n'


@unittest.skipUnless(os.name == "nt", "needs Windows")
class WindowsEnd(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from test_tools import sectors
        folder = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        cls.addClassCleanup(folder.cleanup)
        root = cls.root = Path(folder.name)
        for name in ("Launcher.cs", "GameFolder.cs", "StartWindow.cs"):
            (root / name).write_bytes((ROOT / "packaging" / name).read_bytes().replace(b"@NUMBER@", b"1.0.0").replace(b"@VERSION@", b"1.0.0"))
        (root / "Helper.cs").write_text(HELPER)
        with zipfile.ZipFile(root / "support.zip", "w") as archive:
            archive.writestr("portable.ps1", INSTALLER)
        (root / "disc.iso").write_bytes(b"".join(sectors()))
        portable = root / "data/cache/portable"
        (portable / "python").mkdir(parents=True)
        (portable / "cmake/bin").mkdir(parents=True)
        compiler = Path(os.environ["SystemRoot"]) / "Microsoft.NET/Framework64/v4.0.30319/csc.exe"
        for command in ([f"/out:{portable / 'python/python.exe'}", "Helper.cs"],
                        ["/r:System.Windows.Forms.dll", "/r:System.Drawing.dll", "/r:System.IO.Compression.dll", "/r:System.IO.Compression.FileSystem.dll", "/resource:support.zip,Support",
                         "/out:launcher.exe", "Launcher.cs", "GameFolder.cs", "StartWindow.cs"]):
            subprocess.run([compiler, "/nologo", "/platform:x64", *command], cwd=root, stdin=subprocess.DEVNULL, check=True)
        kernel = cls.kernel = ctypes.WinDLL("kernel32")
        kernel.OpenProcess.restype = ctypes.c_void_p
        kernel.WaitForSingleObject.argtypes = kernel.TerminateProcess.argtypes = [ctypes.c_void_p, ctypes.c_uint]
        kernel.CloseHandle.argtypes = [ctypes.c_void_p]

    def reported(self, report, count):
        """Waits until COUNT programs have written down their numbers. Returns a handle for each."""
        others, end = {}, time.monotonic() + 60
        while len(others) < count:
            for n in set(range(1, count + 1)) - set(others):
                file = Path(f"{report}.{n}")
                if file.is_file() and file.read_text().endswith("\n"):
                    others[n] = self.kernel.OpenProcess(0x100001, False, int(file.read_text()))  # to wait for it and to end it
                    self.assertTrue(others[n], f"program {n} has already ended")
                    self.addCleanup(self.kernel.CloseHandle, others[n])
                    self.addCleanup(self.kernel.TerminateProcess, others[n], 1)
            self.assertLess(time.monotonic(), end, f"{len(others)} of {count} programs were started")
            time.sleep(0.05)
        return [others[n] for n in sorted(others)]

    def start(self, mode, variable="HOLD_REPORT", **more):
        report = self.root / f"{self.id().rsplit('.', 1)[1]}{mode}{variable}"
        program = subprocess.Popen([self.root / "launcher.exe", "--disc", self.root / "disc.iso", "--data-dir", self.root / "data", mode], stdin=subprocess.DEVNULL,
                                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=subprocess.CREATE_NO_WINDOW, env={**os.environ, variable: str(report), **more})
        self.addCleanup(program.wait)
        self.addCleanup(program.kill)
        return program, report

    def gone(self, process, seconds=5):
        return self.kernel.WaitForSingleObject(process, int(1000 * seconds)) == 0

    def test_nothing_outlives_an_ended_exe(self):
        for mode, variable, count in ("--prepare", "HOLD_INSTALLER", 1), ("--prepare", "HOLD_REPORT", 2), ("--direct", "HOLD_REPORT", 2):
            with self.subTest(mode=mode, variable=variable):
                program, report = self.start(mode, variable)
                others = self.reported(report, count)
                program.kill()
                program.wait()
                self.assertEqual([self.gone(other) for other in others], [True] * count)

    def test_an_editor_stays_open_after_the_game(self):
        program, report = self.start("--direct", HOLD_EDITOR="1")
        self.assertEqual(program.wait(60), 0)
        editor = self.kernel.OpenProcess(0x100001, False, int(Path(f"{report}.2").read_text()))
        self.assertTrue(editor, "the editor was closed")
        self.addCleanup(self.kernel.CloseHandle, editor)
        self.addCleanup(self.kernel.TerminateProcess, editor, 1)
        self.assertFalse(self.gone(editor, 2))

    def test_an_editor_stays_open_when_the_same_start_did_the_setup(self):
        """The setup has a job of its own (tools/together.py), and the game of the same start belongs to it."""
        for let_go in (True, False):
            with self.subTest(let_go=let_go):
                script = (f"import subprocess,sys;sys.path.insert(0,{str(ROOT / 'tools')!r});import together\n"
                          "together.run([sys.executable,'-c','pass'])\n"
                          "p=subprocess.Popen([sys.executable,'-c','import time;time.sleep(60)'],stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)\n"
                          "print(p.pid,flush=True);sys.stdin.readline()\n" + ("together.let_go()\n" if let_go else ""))
                with subprocess.Popen([sys.executable, "-c", script], stdin=subprocess.PIPE, stdout=subprocess.PIPE) as process:
                    editor = self.kernel.OpenProcess(0x100001, False, int(process.stdout.readline()))
                    self.addCleanup(self.kernel.CloseHandle, editor)
                    self.addCleanup(self.kernel.TerminateProcess, editor, 1)
                    process.communicate(b"\n")
                self.assertEqual(self.gone(editor, 3), not let_go)


if __name__ == "__main__":
    unittest.main()
