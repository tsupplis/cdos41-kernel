# HDMAINT 4.1

The final output is hdmaint.cmd. The OEM main source is named h70.a86;
the archive does not explain that filename.

The main program and boot stages are recompiled from the CDOS 4.1 OEM
sources. The missing flat loader BDOS is recovered from ossrc/ccpmv31/D8/
LBDOS.A86. Its executable code matches the loader embedded in the original
HDMAINT. The serial text is set to 1031-0000-009373 to match that reference.

rebuild.py reproduces the SID insertion in hdmaint.sub. It merges the two
H86 files up to their EOF records, trims the primary/secondary boot sector
padding, retains the two CP/M boot copies, and inserts the complete bundle
at the labelled placeholder. The FAT secondary stage has a 7C00h assembly
origin; its leading gap is removed. The FAT tertiary stage is padded to
its reserved 2048 bytes. The insertion leaves GENCMD's header intact.

HDMAINT addresses the BIOS reset flag and disk controller using offsets
relative to DS and ES. The reset vector is a far pointer in CODE. Declaring
these BIOS addresses as fixed segments caused GENCMD to list two extra
groups with no corresponding bytes in the file. The build checks that all
declared groups fit before inserting the boot bundle.

The CP/M partition loader tries `CPM.SYS`, `CCPM.SYS`, then `MPM.SYS`.
CP/M and MP/M enter at offset 2500h. Concurrent DOS enters at offset zero.
The FAT partition loader uses its own filename search.

## Installation and cold-boot verification

Verified under PCE with the rebuilt HDMAINT and current `CCPM.SYS`, using
an initially empty disposable 306-cylinder, 4-head, 17-sector hard disk:

| Partition | Layout | Installation | Cold boot without floppies |
| --- | --- | --- | --- |
| CP/M | Cylinders 0–19, type DBh, start LBA 1 | CP/M loader installed and partition verified | CDOS 4.1 reaches `D>` |
| FAT12 | Cylinders 20–39, type 01h, start LBA 1360 | FAT loader installed and partition verified | CDOS 4.1 reaches `C>` |

HDMAINT reported zero bad blocks and successful loader installation for
both partitions. After its requested floppy reboot, PIP4 copied `CCPM.SYS`
from A: to C: and D: with `[RVW]`. Each cold boot used a separate copy of
the resulting disk, selecting its partition through the MBR active flag.
Both floppy images were removed from the test configuration. The emulator
was restarted for each boot, so neither test reused an in-memory kernel.

This covers partition creation, both loader-installation paths, loading the
current kernel and reaching the command processor. It does not claim physical
hardware validation, bad-sector recovery or every partition geometry.


## Build artifacts

`hdmaint.cmd` is the only final command. Headerless loader fragments are
`pcboot1.bin`, `cpmboot2.bin`, `hsetup.bin`, `label.bin`, `cpmlod.bin`,
`pcboot2.bin` and `pcboot3.bin`. The main command before loader insertion is
`h70.raw`; the optional relocatable LBDOS build is `lbdos3.raw`.
GENCMD/LINK86 force temporary `.cmd` output names, which each recipe immediately
renames. No partial `.cmd` files remain after a successful build. The build
checks the FAT loader size and the boundaries of the embedded bundle.
