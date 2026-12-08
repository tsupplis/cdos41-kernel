# STOP.CMD

Running `STOP` at the shell invokes STOP.CMD. It lists processes and memory
usage, then asks for an entry number. Return exits. A positive entry number
selects the recorded process for BDOS P_ABORT. The row marked ** is entry zero.
Calling the external program explicitly with a nonempty command tail displays
the report and exits. The shell's `STOP name window` is a separate TMP command.

STOP snapshots free memory, shared code and the process thread list while
interrupts are disabled. It merges adjoining free memory extents, records
program names and console numbers, then enables interrupts before displaying
the report. Its abort request uses the selected PD offset, console and name.
The retained assembly reconstruction includes unused library procedures and a
reserved sequence of additions at their original offsets.

## PL/M reconstruction

[stop.plm](stop.plm) is reconstructed source, not recovered OEM source.
It builds the default, distributed `stop.cmd` using the shared 1984
[SCD3](../help/scd3.a86) startup and BDOS interface, matching the family used
by the release. Its snapshot record layouts and heading strings follow the
assembly reconstruction. The first 256 CODE bytes match the reference apart
from relocated addresses and the serial number. The compiled command is not
byte-identical: its CODE group is 2,144 bytes versus 3,600 in the release,
and its DATA group is 3,392 bytes versus 3,408.

`make check` exercises the maintained command with synthetic kernel structures and intercepted BDOS calls.

`make check-live` exercises the maintained command under
Concurrent DOS in PCE and requires every captured VGA text frame, including
attributes, to match exactly; only the status line with its clock is excluded.
The script covers the report, entry 99, a non-numeric entry, a command tail,
Return, and a real stop: PIP is started on console 2, stopped as entry 1 from
console 1, absent from the next report, and its console returns to a working
shell. The test uses temporary copies of the system disk and requires PCE,
mtools, the system image and its configured ROMs. To use another bootable
system image, run `python3 test/live.py --system-image /path/to/cdos86.img`;
add `--dump DIR` to keep the screens as text.

The release and PL/M binaries contain the same message strings. Their constant
order and the SCD3 serial number differ, and the "abort failed" and
wrong-version messages are covered only by the synthetic test.

Two exceptional cases intentionally differ in the PL/M build:

- With no selectable processes, a positive entry reports "Entry number too
  large" instead of issuing the release's P_ABORT request with a zero PD.
- At the 65th displayed process, the release's snapshot overlaps the abort
  block and fills its termination word with the PD offset. The PL/M snapshot
  has enough space and sends a zero termination word instead.

Both safety cases are tested.
