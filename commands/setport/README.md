# SETPORT

Annotated assembly reconstruction of Concurrent DOS 4.1 `base/setport.cmd`
(26 August 1984). `setport.a86` is maintained; it builds with ASM86.

## Build and verification

```
make
make check
make clean
```

The build uses ASM86, GENCMD and CMDINFO. The local `helpcode.lib`,
`helpdata.lib` and `helpwork.lib` files supply HELP code, data and workspace.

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

## CMD layout

GENCMD emits CODE, DATA and STACK. The CDOS loader skips the empty EXTRA
slot before STACK. HELP receives the topic in DS:DX and loads ES from DS
to copy it into its workspace in the same DATA group. The resulting CMD
needs no relocation record or post-link edits.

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
