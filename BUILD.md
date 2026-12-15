# Building and testing

## Build and checks

Build: [cpm86-crossdev](https://github.com/tsupplis/cpm86-crossdev), make,
cpmtools, Python 3 and zip. The Makefiles use the installed `cpm86_*`,
`pcdev_*`, Intel PL/M, DRC and PL/I tools; emu2 runs the build-time programs.
The boot build also uses `h862bin` from cpm86-cmdtools. PCE runs the interactive
system and the live regression checks.

| Command | Result |
| --- | --- |
| `make` | Commands, kernel/RSPs, boot sources and ten images |
| `make check` | Command headers, DATE parser, system layout, cursor, boot track and every packaged file/size |
| `make check-tree` | TREE statistics and private FAT directory traversal |
| `make check-batch-strings` | Case-sensitive IF equality, quotes, empty operands and variable concatenation |
| `make check-batch-status` | Native/DOS return-status thresholds and persistence in BATCH |
| `make check-batch-for` | FOR lists, ranges, file snapshots and ordinary command dispatch |
| `make check-batch-call` | Child BAT return, arguments, loop state, status and failure handling |
| `make check-batch-if` | File/directory predicates, full FAT paths and directory-state preservation |
| `make check-batch-expand` | Environment/argument expansion, bounds and per-console isolation |
| `make check-batch-exit` | Explicit/default BATCH status through native BDOS 108 |
| `make check-batch-language` | ECHO forms, script control, SHIFT/GOTO and DOS redirection |
| `make check-graphics` | Assembled graphics guards and adapter gates; PCE VGA/EGA/CGA, EGA monochrome and Hercules checks: pixels, palettes, graphics text/TTY and restoration |
| `make check-hercules` | Native and DOS Hercules graphics, text/cursor/scrolling, exit restoration and plain-MDA rejection |
| `make check-text40` | Booted 40-column text tests on CGA/EGA/VGA: cursor, wrapping, scrolling and restoration |
| `make check-dos-switch` | DOS 37h get/set, native delimiter separation, EXEC sharing and launch persistence |
| `make check-dos-allocation` | 1Bh/1Ch/36h geometry, FAT media pointer, invalid-drive rejection and default-drive preservation |
| `make check-pce` | Boot, console switching, line editing/recall, full-field completion, DIR, PIP, CLS, USER, external SYSDISK.CMD and optional CONFIDD driver loading |
| `make check-type` | OEM/rebuilt TYPE comparison, DOS/CP/M EOF, passwords and paging |
| `make check-set` | OEM/rebuilt SET comparison, persisted attributes, passwords and timestamp settings |
| `make check-setenv` | DOS environment editing, mixed-case persistence, capacity and PATH interoperability |
| `make check-show` | OEM/rebuilt SHOW comparison, media guards, capacity/free space, users and labels |
| `make check-rtc` | Built-XIOS BIOS RTC, calendar bounds, fallback and write-back checks |
| `make check-fat-case` | FAT case-insensitive names, PIP copy/import, ERA and CP/M F4 preservation |
| `make check-fat-labels` | Raw-label isolation, DIR/SDIR counts, SET label protection and DOS label search/open |
| `make check-fat-batch` | FAT-hosted BAT/CMD loading, case flags, EOF forms and buffer refills |
| `make check-sdir` | OEM/rebuilt SDIR comparison on CP/M/FAT12, directory markers/counts, options and paging |
| `make check-redirection` | Native/DOS capture, append, input/echo, binary EOF, failure recovery and return to shell |
| `make check-aliases` | TMP/BATCH DEL execution, argument preservation and common PAUSE text |
| `make test` | Launch PCE with system/tools disks on A:/B: |
| `make dist` | Root-level disk images and disks.zip |
| `make check-release-commands` | Compare 4.11 and rebuilt command behavior in PCE and run the DATE parser cases |
| `make check-dskmaint-live` | Format a disposable FAT floppy and verify empty-disk recovery and both system filenames at cold boot |
| `make check-dform-live` | Format/verify DOS 360K–1.44M, test native FAT I/O and cold boot with the normal distribution kernel |
| `make check-floppy-boot` | Cold boot DOS 180K–1.44M with the normal distribution kernel |
| `make check-floppy-bios` | DOS last-sector, cross-head and cross-cylinder reads on 360K–1.44M media |
| `make check-dist` | Build and verify the disk archive |
| `make clean` | Remove generated build outputs, media and releases |
