# DOS date and time commands

DATE.EXE is built from the OEM 4.1 PCDATE.A86 with the documented short-year
pivot fix. Its original regression test is retained in test/datecheck.asm;
`make check` runs 54 parser cases without changing a clock.

Native DATE.CMD is separate in commands/date. This directory is reserved for
DOS-family DATE.EXE and TIME.EXE.

TIME.EXE is reconstructed from the CDOS 4.11 executable. LINK86 places
the stack at paragraph 0058h, 80 bytes above the release location. Its
2,560-byte output includes one additional 512-byte page of zeros and
the corresponding MZ page count and checksum. Code and data match 4.11.

`make check-time` checks the current-time line and input prompt at five
synthetic times without setting a clock. The release space-pads single-digit
hours and zero-pads the other fields.
