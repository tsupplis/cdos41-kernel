"""Exercise the packaged CDOS RUN80 runtime on disposable PCE media."""
import argparse
import os
import re
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
MEDIA = ROOT / "media"


def run(work, *args):
    result = subprocess.run(args, cwd=work, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if result.returncode:
        raise RuntimeError(f"{args}: {result.stdout.decode(errors='replace')}")


def twist(work, action, source, dest):
    run(work, sys.executable, ROOT / "tools/pack_floppy_order.py", action, source, dest)


def prepare(work, cpu):
    shutil.copy(MEDIA / "diskdefs", work)
    shutil.copyfile(MEDIA.parent/'tests/work/os.img', work/'cdos86.img')
    (work / "rom").symlink_to(MEDIA / "rom", target_is_directory=True)
    config = (MEDIA / "cdos86.cfg").read_text()
    # Override only the CPU in this disposable copy of the user's PCE config.
    config, count = re.subn(r'(?m)(^cpu\s*\{\s*model\s*=\s*)"[^"]+"', rf'\g<1>"{cpu}"', config)
    assert count == 1, "expected one CPU model in the PCE configuration"
    (work / "test.cfg").write_text(config.replace('"sdl"', '"null"').replace('"sdl:lowpass=5000"', '"null"'))
    twist(work, "untwist", (MEDIA.parent/'tests/work/data.img'), "tools.raw")
    run(work, "cpmcp", "-f", "ccpm86-320", "tools.raw", "0:run80.cmd", "run80.cmd")
    assert (work / "run80.cmd").read_bytes() == (ROOT / "commands/run80/run80.cmd").read_bytes()
    twist(work, "untwist", (MEDIA.parent/'kernel/tests/work/blank.img'), "test.raw")

    def install(filename):
        run(work, "cpmcp", "-f", "ccpm86-320", "test.raw", filename, "0:")

    install("run80.cmd")
    for src in sorted(HERE.glob("*.asm")):
        if src.stem == "dosvec":
            run(work, "nasm", "-f", "bin", src, "-o", "dosvec.com")
        else:
            (work / src.name).write_bytes(src.read_text().replace("\n", "\r\n").encode() + b"\x1a")
            run(work, "cpm_asm80", src.stem)
            run(work, "hexcom", src.stem + ".hex")
        install(src.stem + ".com")
    for src in sorted(HERE.glob("*.a86")):
        shutil.copy(src, work)
        run(work, "cpm86_asm86", src.name)
        run(work, "cpm86_gencmd", src.stem + ".h86")
        install(src.stem + ".cmd")
    (work / "dosok.com").write_bytes(bytes.fromhex("ba 0c 01 b4 09 cd 21 b8 00 4c cd 21") + b"DOS OK\r\n$")
    (work / "empty.com").touch()
    (work / "large.com").write_bytes(bytes(497 * 128))
    (work / "input.dat").write_bytes(bytes(range(128)))
    for name in ("dosok.com", "empty.com", "large.com", "input.dat"):
        install(name)
    # CONOWNER requests B:A.COM. A real, blocking guest exposes a stray child.
    run(work, "cpmcp", "-f", "ccpm86-320", "test.raw", "biosio.com", "0:a.com")
    twist(work, "twist", "test.raw", "cdostools.img")


class Console:
    def __init__(self, process, work):
        self.process = process
        self.snapshot = work / "screen"
        kernel = (ROOT / "kernel/sysgen/ccpm.sys").read_bytes()
        self.sysdat = int.from_bytes(kernel[12:14], "little")
        symbols = (ROOT / "kernel/con/squid.sym").read_text()
        self.top = int(re.search(r"\b([0-9A-F]{4}) TOPSCREEN\b", symbols)[1], 16)

    def send(self, line):
        self.process.stdin.write(line + "\n")
        self.process.stdin.flush()

    def memory(self, address, length):
        self.snapshot.unlink(missing_ok=True)
        self.send(f'c 300000\nsave "screen" bin {address} {length:x}')
        deadline = time.monotonic() + 10
        while not self.snapshot.exists() or self.snapshot.stat().st_size != length:
            if self.process.poll() is not None or time.monotonic() >= deadline:
                raise RuntimeError("PCE memory snapshot timed out")
            time.sleep(.01)
        return self.snapshot.read_bytes()

    def screen(self):
        cells = self.memory("b800:0", 4000)[:3840:2].decode("cp437")
        return "\n".join(cells[i:i + 80].rstrip() for i in range(0, len(cells), 80)).rstrip()

    def wait(self, marker, *, command=None, prompt=None):
        for _ in range(100):
            screen = self.screen()
            body = screen
            if command is not None:
                echo = ">" + command + "\n"
                if echo not in body:
                    continue
                body = body.rsplit(echo, 1)[1]
            if marker in body and (prompt is None or body.endswith(prompt)):
                return
        raise AssertionError(f"Missing {marker!r} after {command!r}\n{screen}")

    def command(self, line, marker, prompt="A>"):
        keys = {":": "+Shift Semicolon -Shift", " ": "Space", ".": "Period", "?": "+Shift Slash -Shift"}
        for ch in line:
            self.send("key " + keys.get(ch, ch) + "\nc 18000")
        self.send("key Return")
        self.wait(marker, command=line, prompt=prompt)

    def switch(self, number):
        self.send(f"key +Ctrl +Alt {number} -Alt -Ctrl")
        for _ in range(80):
            if self.memory(f"{self.sysdat:x}:{self.top:x}", 1)[0] == number - 1:
                return
        raise AssertionError(f"console {number} did not become active")

    def guests(self, count, nec=True):
        assert self.memory(f"{self.sysdat:x}:98", 3) == bytes([count, 0, int(nec)])


def verify(c, cpu):
    c.wait("A>", prompt="A>")
    boot = c.screen()
    hardware = boot.split("Hardware Supported :", 1)[1].split("Diskette Drive(s)", 1)[0]
    assert ("8080 Emulation : V20/V30" in hardware) == (cpu != "8088"), boot
    c.guests(0, cpu != "8088")
    c.command("b:runstat", "RUN80 STATUS OK")
    c.command("b:run80", "Usage: RUN80")
    c.command("b:dosok", "DOS OK")
    c.command("b:run80 b:missing", "program not found")
    c.command("b:run80 b:?.com", "Usage: RUN80")
    c.command("b:run80 b:args.cmd", "Usage: RUN80")
    args = "b:run80 b:args a:one.txt b:two.bin"
    if cpu == "8088":
        c.command(args, "require a NEC V20 or V30")
        return
    c.command(args, "BASE PAGE OK")
    for name in ("empty", "large"):
        c.command("b:run80 b:" + name, "Empty or oversized")
    c.switch(2)
    c.wait("A>", prompt="A>")
    c.switch(1)
    c.command("b:conowner", "CONSOLE BUSY REJECTED")
    c.command("b:dosvec", "VECTORS AVAILABLE")
    c.command("b:", "", prompt="B>")
    c.command("run80 fileio", "RECORD READY", prompt=None)
    c.switch(2)
    c.command("b:dosvec", "VECTORS RESERVED")
    c.command("b:dosok", "DOS OK")
    c.command("b:run80 b:biosio.com", "BIOS INPUT READY", prompt=None)
    c.guests(2)
    c.send("key k")
    c.wait("X BIOS OK", prompt="A>")
    c.guests(1)
    c.command("b:dosvec", "VECTORS RESERVED")
    c.switch(1)
    c.wait("RECORD READY")
    c.send("key x")
    c.wait("RECORD CLOSED", prompt="B>")
    c.guests(0)
    c.command("dosvec", "VECTORS AVAILABLE", prompt="B>")
    c.command("run80 hwspin", "SPIN RUNNING", prompt=None)
    c.switch(2)
    c.command("b:dosok", "DOS OK")
    c.guests(1)  # The spin loop still owned the NEC session during DOS execution.
    c.switch(1)
    c.wait("SPIN PASSED", prompt="B>")
    c.command("run80 biosio", "BIOS INPUT READY", prompt=None)
    c.switch(2)
    c.command("b:memhold", "MEMORY HELD", prompt=None)
    c.switch(3)
    c.wait("A>", prompt="A>")
    # Each holder is limited by MEMMAX. Fill the remaining guest-sized
    # regions from a second process before exercising allocation failure.
    c.switch(4)
    c.command("b:memhold", "MEMORY HELD", prompt=None)
    c.switch(3)
    c.command(args, "Not enough memory")
    c.switch(4)
    c.send("key x")
    c.wait("MEMORY HELD", prompt="A>")
    c.switch(3)
    c.switch(2)
    c.send("key x")
    c.wait("MEMORY HELD", prompt="A>")
    c.switch(3)
    c.command(args, "BASE PAGE OK")
    c.switch(1)
    c.send("key k")
    c.wait("X BIOS OK", prompt="B>")
    # STOP takes a one-based window number. Kill one of two guests, then
    # the last guest. DOS may replace the vectors only after both retire.
    c.command("run80 biosio", "BIOS INPUT READY", prompt=None)
    c.switch(2)
    c.command("b:run80 b:a", "BIOS INPUT READY", prompt=None)
    c.guests(2)
    c.switch(3)
    c.command("stop biosio 1", "")
    c.command("b:dosvec", "VECTORS RESERVED")
    c.guests(1)
    c.command("stop a 2", "")
    c.command("b:dosvec", "VECTORS AVAILABLE")
    c.guests(0)
    c.command(args, "BASE PAGE OK")


def check(work, cpu, pce):
    prepare(work, cpu)
    with (work / "monitor.log").open("w") as log, subprocess.Popen(
        [pce, "-c", "test.cfg", "-t", "null", "-g", "vga"], cwd=work, stdin=subprocess.PIPE,
        stdout=log, stderr=subprocess.STDOUT, text=True, env=dict(os.environ, SDL_AUDIODRIVER="dummy",
                                                                   SDL_VIDEODRIVER="dummy")
    ) as process:
        try:
            verify(Console(process, work), cpu)
            process.stdin.write("q\n")
            process.stdin.flush()
            assert process.wait(timeout=10) == 0
        finally:
            if process.poll() is None:
                process.kill()
    if cpu != "8088":
        twist(work, "untwist", "cdostools.img", "after.raw")
        run(work, "cpmcp", "-f", "ccpm86-320", "after.raw", "0:output.dat", "readback")
        assert (work / "readback").read_bytes() == (work / "input.dat").read_bytes()
    print(f"PASS packaged CDOS RUN80 on {cpu}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cpu", choices=("8088", "v20", "v30"), default="v20")
    parser.add_argument("--pce", default="pce-ibmpc")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="run80-") as tmp:
        check(Path(tmp), args.cpu, args.pce)
