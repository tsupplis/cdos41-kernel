# SETPORT

Annotated assembly reconstruction of Concurrent DOS 4.1 `base/setport.cmd`
(26 August 1984). `setport.a86` is maintained; it builds with ASM86.

## Build and verification

```
make
make check
make clean
```

The build uses `cpm86_asm86`, `cpm86_gencmd`, `cmdinfo` and Python 3.
SETPORT and SETUP share the reconstructed HELP code, initialized data and
workspace in `../function/shared/`; the Makefile maps that directory to
the assembler's E: drive. Every one of the 2,950 loaded instructions is
written as assembly. Data directives contain copyrights, strings, tables,
workspace and padding only.

## Usage

```
SETPORT
SETPORT HELP
SETPORT P3 1200 7 ODD 2 INRX ODNX
```

With no arguments, function-key menus select serial format and input/output
protocols. Escape applies settings and returns to the preceding menu; F1
opens context help from `HELP.HLP`. Interactive mode requires a local console;
serial terminals can use the command line.

| Argument | Values |
| --- | --- |
| Device | P3 = printer 3 / serial 0; P4 = printer 4 / serial 1 |
| Baud | 110, 150, 300, 600, 1200, 2400, 4800, 9600 |
| Word length | 5, 6, 7, 8 |
| Parity | NONE, ODD, EVEN |
| Stop bits | 1, 2 |
| Protocol | I or O, then D/N, R/N, X/N |

I/O selects input/output. D enables DTR/DSR, R enables RTS/CTS, X enables
XON/XOFF; N disables that position. All eight masks are accepted, including
INNN/ONNN. The example selects input RTS/CTS + XON/XOFF and output DTR/DSR +
XON/XOFF. Separate tokens with spaces. Unspecified serial fields retain the
hardware settings read at startup; protocol handlers update XIOS masks.

## Relationship to CONFIG

SETPORT is a recognizable extension of the earlier CONFIG implementation:
UART detection, divisor/format packing, token scanning, length-prefixed string
output and menu rendering follow the same design. It adds a main menu,
per-port input/output protocol menus, protocol tokens, and an embedded HELP
V2.0 engine with console image save/restore and a local line editor. The HELP
engine shares structure with the archived HELP PL/M source. The common
assembly is reconstructed from SETPORT and SETUP; it is not the archived
PL/M compiled into these commands. The version test requires BDOS 163 value
1441h.

## Original CMD layout

| File offset | Size | Contents |
| --- | ---: | --- |
| 0000h | 0080h | CMD header |
| 0080h | 1CC0h | CODE |
| 1D40h | 2780h | DATA |
| 44C0h | 0130h | STACK |
| 45F0h | 0010h | Disk-record padding |
| 4600h | 0080h | Relocation records, terminator and unloaded residue |

Within CODE, the copyright occupies 0003h–0047h, utility alignment
0AEAh–0AEFh, HELP copyright 0AF3h–0B30h, and final padding 1CBDh–1CBFh.
All other CODE bytes are instructions, including retained unused interfaces.

GENCMD emits an empty EXTRA descriptor before STACK. `header.py` validates
that exact output layout, removes the empty descriptor, restores the original
relocation header fields and appends the original final disk record. Its two
relocations refer to DATA segment words at CODE 0B53h and 0B60h. The zero
terminator is followed by stale linker-buffer bytes, which resemble older
protocol code but lie outside every loaded group and are never executed.
They are preserved explicitly as file-format data. No payload patching occurs.

## Source organization

The source follows execution from startup and OS/console checks through
UART detection, format packing, command-tail token dispatch, configuration
menus, input/output protocol updates, and the display primitives. The
embedded HELP section then documents its BDOS wrappers, screen save/restore,
index lookup, topic parsing/listing, paging and local line editor. Shared
entries and indirect callbacks have names describing their role.

DATA uses explicit length words, quoted text, symbolic handler/string
pointers and typed workspace fields. Comments before DATA define the menu,
positioned-string, key-box and nine-byte command-token records. EQU aliases
identify mutable characters within strings without duplicating storage.
The loader base page and private stacks are distinguished from XIOS offsets.
