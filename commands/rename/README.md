# DOS REN

Reverse engineered from the CDOS 4.11 release of `REN.EXE`.
The RASM86/LINK86 source layout and Makefile follow ERASE and PATH.
This directory produces DOS `REN.EXE`; `../ren` remains the native `REN.CMD`.

## Command line

```
REN [drive:]oldname[.ext] newname[.ext]
```

Source comes first, unlike native REN's `new=old` syntax. The command uses
native BDOS F_PARSE (152) for 8.3 names and DOS FCB rename (17h), including
the parser's wildcard handling. It does not implement DOS pathname rename
(56h). Missing/blank operands, parser errors, invalid drives and failed
rename have their original messages. The original separator table and
unused uppercase helper remain documented in the source.

## Executable layout

`pcren.a86` labels every routine, branch, message and buffer. Executable
instructions are mnemonics, including the 69 NOPs in the patch reserve.
DB is used only for data. No instruction encoding exceptions are required.
The 280 executable bytes at code offsets 0080h–0197h match directly.

The single MZ relocation is the DATA segment immediate at code offset 0081h.
Execution starts at CS:0080h. DATA begins at paragraph 001Ah and occupies
0239h bytes. LINK86 places the 128-byte stack at paragraph 0040h, 32 bytes
above the 4.11 location, and calculates the executable checksum. Only the
stack segment and checksum words differ from the 2,048-byte release file.
