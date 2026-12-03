"""Check native BDOS 47 in PCE against the packaged kernel and its SUP symbols."""
import argparse
from pathlib import Path
import re
import subprocess
import tempfile

from check import MEDIA, build_probes, prepare_disks

ROOT = MEDIA.parent
CASES = ("replace", "header", "allocation", "no-code", "cancel")


def word(data, offset):
    return int.from_bytes(data[offset:offset + 2], "little")


def symbols_for(module):
    listing = (ROOT / f"kernel/con/{module}.sym").read_text()
    return {name: int(addr, 16) for addr, name in re.findall(
        r"\b([0-9A-F]{4}) ([A-Z][A-Z0-9]*)\b", listing)}


def check(folder, case, npx):
    probes = build_probes(folder)
    if case == "replace":
        caller = folder / "rchain.cmd"
        image = bytearray(caller.read_bytes())
        image[0x7f] |= 0x40  # optional 8087 for the caller only
        caller.write_bytes(image)
    else:
        child = folder / "rbad.cmd"
        image = bytearray()
        if case in ("allocation", "cancel"):
            image = bytearray((folder / "rleaf.cmd").read_bytes())
            image[5:9] = bytes.fromhex("00 80 00 80")  # 512 KiB minimum and maximum
        elif case == "no-code":
            image = bytes(128)  # readable CMD header with no groups
        child.write_bytes(image)
        probes.append(child)
    prepare_disks(folder, probes)
    if npx:
        with (folder / "cdos86.cfg").open("a") as cfg:
            cfg.write('\nnpx { model = "8087" }\n')

    # GENCCPM fixes the module segments in the packaged kernel's SYSDAT.
    kernel = (ROOT / "kernel/sysgen/ccpm.sys").read_bytes()
    sysdat = kernel[128 + 16 * word(kernel, 1):]
    sup = word(sysdat, 2)
    symbols = symbols_for("sup")
    commands = ["c f000000", 'save "boot" bin b800:0 fa0']

    def launch(name):
        for char in "b:" + name:
            key = {":": "+Shift Semicolon -Shift", " ": "Space"}.get(char, char)
            commands.extend(["key " + key, "c 18000"])
        commands.append("key Return")

    def stop(label):
        commands.append(f"gb {sup:x}:{symbols[label]:x}")

    def snapshot(name):
        commands.append(f'save "{name}" bin ds:0 10000')

    launch({"replace": "rparent", "header": "rtry"}.get(case, "rparent status"))
    stop("CHAINENT")
    snapshot("before")
    size = 352 if npx else 320
    if case == "replace":
        # The last word is padding in both extended UDA formats.
        commands.append(f"e ss:{size - 2:x} 5a a5")
        stop("GCIFO")
        commands.append(f'save "tag" bin ss:{size - 2:x} 2')
    else:
        if case == "cancel":
            # Deliver a real Ctrl-C while the loader unwinds the failed allocation.
            stop("LDOUT")
            commands.append("key +Ctrl c -Ctrl")
            stop("CLILNAB")
            snapshot("pending")
        stop("CLIRMPD")
    snapshot("after")
    if case == "replace":
        # DCONT1 follows RTM's save of the outgoing process context.
        rtm = word(sysdat, 10)
        saved = symbols_for("rtm")["DCONT1"]
        commands.append(f"gb {rtm:x}:{saved:x}")
        snapshot("saved")
    commands.extend(["c 1000000", 'save "result" bin b800:0 fa0', "q"])
    with (folder / "monitor.log").open("wb") as log:
        subprocess.run(["pce-ibmpc", "-c", "cdos86.cfg", "-t", "null", "-g", "vga"],
                       cwd=folder, input=("\n".join(commands) + "\n").encode(),
                       stdout=log, stderr=subprocess.STDOUT, check=True, timeout=60)

    def screen(name):
        cells = (folder / name).read_bytes()[:3840:2].decode("cp437")
        return "\n".join(cells[i:i + 80].rstrip() for i in range(0, len(cells), 80)).rstrip()

    assert screen("boot").endswith("A>"), screen("boot")
    before, after = ((folder / name).read_bytes() for name in ("before", "after"))
    pd = word(before, symbols["RLR"])
    assert word(after, symbols["RLR"]) == pd
    old, new = (word(data, pd + symbols["PUDA"]) for data in (before, after))
    result = screen("result")
    if case == "replace":
        flag, mask = ("PFLAG", "PF8087") if npx else ("PSFLAG", "PSFEM87")
        assert word(before, pd + symbols[flag]) & symbols[mask], "wrong caller UDA type"
        sd = word(kernel, 3) + word(kernel, 1)
        start = sd * 16 + symbols.get("DISPSTKBASE", symbols["INITTOS"])
        end = sd * 16 + symbols["DSPTCHTOS"]
        assert new != old, "did not observe the caller handoff"
        assert new * 16 + size <= start or end <= new * 16, (
            f"{size}-byte CHAIN UDA at {new * 16:05x} overlaps dispatcher stack {start:05x}..{end:05x}")
        assert (folder / "tag").read_bytes() == b"\x5a\xa5", "UDA extension was lost"
        saved = (folder / "saved").read_bytes()
        assert word(saved, symbols["RLR"]) == pd and word(saved, pd + symbols["PUDA"]) == new
        assert "PASS rleaf" in result and "PASS rparent" in result, result
    elif case == "header":
        assert new == old, "header rejection changed the caller's UDA"
        assert "HEADER REFUSED" in result, result
    else:
        assert new != old and after[symbols["CLITERM"]], "return to released caller enabled"
        error = symbols["ENOCSEG"] if case == "no-code" else symbols["ENOMEMORY"]
        assert word(after, symbols["CLIERR"]) == error, "unexpected loader failure"
        if case == "cancel":
            pending = (folder / "pending").read_bytes()
            assert word(pending, pd + symbols["PFLAG"]) & symbols["PFCTLC"]
            assert word(pending, pd + symbols["PRETCODE"]) == 0xfffe
            error = 0xfffe
        assert f"PARENT STATUS {error:04X}" in result, result
        assert "RETURN" not in result and "HEADER REFUSED" not in result, result
    assert "FAIL " not in result and result.endswith("A>"), result
    print(f"PASS native CHAIN {case}" + (f" ({size}-byte UDA)" if case == "replace" else ""))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--8087", action="store_true", dest="npx", help="use a PCE with 8087 support")
    parser.add_argument("--case", choices=CASES)
    args = parser.parse_args()
    scratch = ROOT / "local"
    scratch.mkdir(exist_ok=True)
    for case in ([args.case] if args.case else CASES):
        with tempfile.TemporaryDirectory(prefix="chain-", dir=scratch) as work:
            check(Path(work), case, args.npx)
