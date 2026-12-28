# DOS COPY

Recompiled from CDOS 4.1 OEM PCCOPY.A86 and adapted for parity with 4.11.
The independent reference in `../../base/copy.exe` came from `cdos-4.11-1.img`.

## 4.11 alignment

The recovered, labelled command-tail routine in the original patch area
rejects a backslash in either source or destination before copying files.
It prints `To use a path, map to a floating drive.` and exits directly through
CCPRET. It deliberately does not call ABORT, which deletes a temporary file.
Plain names, drive prefixes and plus-sign concatenation retain their behavior.
Like 4.11, the routine scans the complete 128-byte tail buffer.

The code begins at CODE:003Bh; the old loop entry at CODE:009Dh calls it.
The message occupies DATA:0000h. Remaining patch reserves and the unreachable
old loop instructions are retained to preserve the historical layout.
Instructions are written as assembly, with data declarations only for data.

## Verification

`make test` checks the MZ signature and LINK86 checksum, then runs nine
command-tail cases against the rebuilt executable. The emu2 harness stubs
output and direct exit and checks that invalid paths avoid deletion cleanup.
The suite covers filenames, drive prefixes, concatenation and /V.
