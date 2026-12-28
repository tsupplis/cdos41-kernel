# INITDIR

This optional command builds from the CDOS 4.1 OEM PL/I sources.
The distribution uses the [C version](../initdir/README.md).

## Memory and timestamps

The loaded DATA occupies 0420h paragraphs. PL/I startup needs another
0041h paragraphs. Rounding up in 8 KiB steps gives a 24 KiB DATA minimum.

GETXFCB saves a 21-byte record only when another slot fits. A full buffer
defers that entry. Further passes resume by XFCB count and write the sector
they updated. Matching a file marks its slot without hiding later entries.
The table index and match result use 15-bit precision.

`make check` validates the CMD structure and 24 KiB DATA minimum. A
temporary RASM-86 driver exercises the linked GETXFCB and COMPARE under
emu2 at capacity and after resetting the table.
