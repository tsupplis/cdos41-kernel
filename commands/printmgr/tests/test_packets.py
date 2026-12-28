"""Check the real 16-bit formatter and arguments at the queue boundary."""
from pathlib import Path
import subprocess
import tempfile

command = Path(__file__).resolve().parent / "work/packet.cmd"
with tempfile.TemporaryDirectory() as directory:
    work = Path(directory)

    def run(*args):
        return subprocess.run(["emu2", str(command), *args], cwd=work,
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                              timeout=15, check=True).stdout

    for size in (127, 128, 129, 1024):
        payload = b"X" * size
        (work / "sample.txt").write_bytes(payload + b"\x1a")
        log = run("sample.txt", "[nofeed,margin=0]")
        data = (work / "result.bin").read_bytes()
        # CP/M files are record padded. Compare every byte up to text EOF.
        assert data.split(b"\x1a", 1)[0] == payload, (size, len(data), log)

    # Use the largest supported page margin. The numbered footer crosses
    # a packet boundary, and the final text byte starts the second page.
    nl = b"\r\n"
    body = nl.join([b"1", b"2", b"3", b"4", b"5"])
    (work / "sample.txt").write_bytes(body + b"\x1a")
    log = run("sample.txt", "[nofeed,margin=0,formsize=104,pagesize=4,number]")
    expected = (nl*50 + body[:-1] + nl*26 + b" "*36 + b"   1" + nl*24 +
                nl*50 + b"5" + nl*28 + b" "*40 + b"   2")
    data = (work / "result.bin").read_bytes().split(b"\x1a", 1)[0]
    assert data == expected, (len(data), len(expected), log)

    for job in ("256", "0x", "99999"):
        assert b"Sent delete" not in run("delete", job), job
    assert b"Sent delete" not in run("delete")
    assert b"Sent delete" in run("delete", "0")
    (work / "fail.end").touch()
    log = run("sample.txt")
    assert b"Unsuccessful" in log and b"file system error" in log and b"Successful" not in log, log
print("PASS: four print lengths, two numbered pages, five delete arguments and a failed FINISH reply")
