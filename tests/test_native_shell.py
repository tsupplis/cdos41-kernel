#!/usr/bin/env python3
"""Check resident and BATCH command handling on disposable media."""

from pathlib import Path
import tempfile, subprocess, shutil, re
from test_alias import ROOT as R

F = Path(tempfile.mkdtemp(prefix="cdos-native-shell-"))
print("Diagnostics:", F, flush=True)


def run(*args):
    return subprocess.run(args, cwd=F, check=True, capture_output=True)


shutil.copyfile(R / "media/diskdefs", F / "diskdefs")
run("python3", str(R/"tools/pack_floppy_order.py"), "untwist", str(R/"tests/work/os.img"), "logical.img")
(F/"native.bat").write_bytes(b"PATH=BatchValue\r\nB:XSYS.CMD [OFF]\r\nB:XSYS.CMD [ON]\r\nPATH\r\n")
(F/"badnum.bat").write_bytes(b"USER 100\r\nCOMSIZE=1024\r\nADDMEM=1234\r\n")
(F/"badopt.bat").write_bytes(b"PRINTER=0.5\r\nSUSPEND=ON EXTRA\r\n8087=OFF EXTRA\r\n")
(F/"badprn.bat").write_bytes(b"PRINTER=1\r\nPRINTER=99\r\nPRINTER\r\n")
(F/"badord.bat").write_bytes(b"ORDER=COM,INVALIDTYPE\r\nORDER\r\n")
run("cpmcp", "-f", "ccpm86-320", "logical.img", "native.bat", "badnum.bat",
    "badopt.bat", "badprn.bat", "badord.bat", "0:")
run("python3", str(R/"tools/pack_floppy_order.py"), "twist", "logical.img", "cdos86.img")
run("mformat", "-C", "-i", "fat.img", "-t", "40", "-h", "2", "-n", "8", "-c", "2", "::")
run("mcopy", "-i", "fat.img", str(R/"commands/path/path.cmd"), "::NPATH.CMD")
run("mcopy", "-i", "fat.img", str(R/"commands/sysdisk/sysdisk.cmd"), "::XSYS.CMD")
run("mmd", "-i", "fat.img", "::FIRST")
cfg = (
    (R / "media/cdos86.cfg")
    .read_text()
    .replace('driver = "sdl"', 'driver = "null"')
    .replace('driver      = "sdl:lowpass=5000"', 'driver      = "null"')
    .replace('file     = "cdostools.img"', 'file     = "fat.img"')
)
cfg = re.sub(r'(?m)^path\s*=\s*"([^"\n]+)"', lambda m: 'path = "' + str((R / "media" / m[1]).resolve()) + '"', cfg)
(F / "cdos86.cfg").write_text(cfg)
c = ["c f000000"]
keys = {
    " ": "Space",
    ".": "Period",
    ":": "+Shift Semicolon -Shift",
    "[": "LeftBracket",
    "]": "RightBracket",
    "*": "+Shift 8 -Shift",
    "/": "Slash",
    ",": "Comma",
    "=": "Equal",
    "\\": "Backslash",
}


def key(k):
    c.extend(["key " + k, "c 200000"])


def command(text, label):
    for ch in "cls":
        key(ch)
    key("Return")
    c.append("c 1000000")
    for ch in text:
        key(keys.get(ch, "+Shift "+ch.lower()+" -Shift" if ch.isupper() else ch))
    key("Return")
    c.extend(["c 4000000", f'save "{label}.bin" bin b800:0000 fa0'])


cases = [
 ("path=MixedValue", "pathset", "A>"),
 ("path", "pathquery", "PATH=MixedValue"),
 ("b:npath.cmd", "externalpath", "PATH=MixedValue"),
 ("b:npath.cmd=ExternalValue", "externalset", "A>"),
 ("path", "externalverify", "PATH=ExternalValue"),
 ("path=", "pathclear", "A>"),
 ("path", "cleared", "PATH="),
 ("sysdisk", "no-builtin", "Can't Find Command"),
 ("b:xsys.cmd a:", "sysset", "A>"),
 ("b:xsys.cmd", "sysquery", "A:"),
 ("b:xsys.cmd [off]", "sysoff", "The system drive is off"),
 ("b:xsys.cmd [on]", "syson", "A:"),
 ("b:xsys.cmd b:\\first", "syssub", "A>"),
 ("b:xsys.cmd", "subquery", "B:\\FIRST"),
 ("a:native.bat", "batch", "PATH=BatchValue"),
 ("path", "batchpath", "PATH=BatchValue"),
 ("b:xsys.cmd a:", "reset", "A>"),
 ("order=com,cmd,exe,bat", "reorder", "Search Order =  COM,CMD,EXE,BAT"),
 ("order=com,invalidtype", "badorder", "Search Order =  COM,CMD,EXE,BAT"),
 ("order=com,a:cmd", "badqual", "Search Order =  COM,CMD,EXE,BAT"),
 ("a:badord.bat", "batchorder", "Invalid ORDER file type, IGNORED"),
 ("order", "parentorder", "Search Order =  COM,CMD,EXE,BAT"),
 ("b:xsys", "lookup", "A:"),
 ("order=cmd,com,exe,bat", "restore", "Search Order =  CMD,COM,EXE,BAT"),
 ("user   07", "seven", "User Number = 7"),
 ("user 100", "baduser", "User Number = 7"),
 ("user a:1", "baddrive", "User Number = 7"),
 ("user 1.5", "baddecimal", "User Number = 7"),
 ("user 1 0", "badextra", "User Number = 7"),
 ("user 0", "zero", "User Number = 0"),
 ("comsize = 128", "comsize", "Memory Allocation Size = 128K"),
 ("comsize=1024", "badsize", "Memory Allocation Size = 128K"),
 ("addmem=256", "addmem", "Additional Memory Allocation = 256K"),
 ("addmem=1234", "badadd", "Additional Memory Allocation = 256K"),
 ("printer=1", "printer", "Printer Number = 1"),
 ("printer=0.5", "badprinter", "Printer Number = 1"),
 ("suspend=off", "off", "Suspend = OFF"),
 ("suspend=on extra", "badsuspend", "Suspend = OFF"),
 ("8087=off extra", "bad8087", "Invalid 8087 State"),
 ("a:badnum.bat", "batchnum", "Additional Memory Allocation = 256K"),
 ("a:badopt.bat", "batchopt", "Suspend = OFF"),
 ("a:badprn.bat", "batchprn", "Invalid Printer Number"),
 ("printer", "parentprn", "Printer Number = 1"),
]
for text,label,expected in cases: command(text,label)
c += ["q"]
with (F/"pce.log").open("wb") as log:
 subprocess.run(["pce-ibmpc","-c","cdos86.cfg","-t","null","-g","vga"],cwd=F,input=("\n".join(c)+"\n").encode(),stdout=log,stderr=log,timeout=300,check=True)
for text,label,expected in cases:
 b=(F/(label+".bin")).read_bytes()
 screen="\n".join(bytes(b[j:j+160:2]).decode("ascii","replace").rstrip() for j in range(0,3840,160))
 (F/(label+".txt")).write_text(screen)
 assert expected in screen,(text,expected,screen)
 assert screen.rstrip().endswith("A>"),(text,screen)
 if label.startswith("bad"):
  assert "IGNORED" in screen,(text,screen)
 if label in ("batchnum","batchopt"):
  assert screen.count("IGNORED")==3,(text,screen)
 if label=="batchorder":
  assert "Search Order =  COM,CMD,EXE,BAT" in screen,screen
 if label=="parentprn":
  assert expected in screen.splitlines(),screen
 if label=="batch":
  assert "The system drive is off" in screen,screen
  assert "Can't Find Command" not in screen,screen
print("PASS: TMP/BATCH PATH query/set/clear and PATH.CMD; SYSDISK is external-only and works from TMP/BATCH")
print("PASS: TMP and BATCH settings reject partial operands and preserve the previous values")
print("PASS: invalid ORDER preserves TMP and BATCH command lookup")
shutil.rmtree(F)
