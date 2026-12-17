# SETUP.CMD

SETUP customizes the IBM PC/XT XIOS. Run it from a local console. F1 opens
the current topic in HELP.HLP. Escape at the main menu exits. F10 opens the
update menu, where F3 selects a drive and F5 writes its CCPM.SYS. The new
settings take effect when that system next boots.

| Main menu key | Setting |
| --- | --- |
| F3 | Save current programmable function keys or serial settings |
| F4 | MDisk size and starting segment |
| F5 | Diskette head step time |
| F6 | Verify after diskette writes |
| F7 | Serial port assignment to printer or terminal |
| F8 | Maximum memory per process, 064–999 KiB |
| F9 | Color monitor scroll mode |

The command-tail table recognizes `/PARAM`, `/MDISK`, `/HEAD`, `/VERIFY`,
`/SERIAL` and `/MEMORY` to enter their menus directly. `/PFKSAVE` and
`/PORTSAV` preselect the corresponding save flag and enter the main menu.
The comparison uses the supplied tail length and uppercase bytes. A prefix
selects the first matching entry. An unmatched tail falls through to the
main menu.

For example, `SETUP /VERIFY` opens the same menu as F6. F1 there looks
up the two-word topic `SETUP VERIFY` in HELP.HLP.

## Relationship to CCP/M SETUP

The two programs share the function-key menu design, MDisk arithmetic,
diskette timing and verification logic, and console drawing routines.
The CCP/M version updates a configuration sector. CDOS opens CCPM.SYS,
uses its header to locate the configuration, checks the 16-byte
`Setup Buffer ==>` signature, then replaces the 512-byte configuration
block. The CDOS program also has serial-console assignment, a per-process
memory limit, scroll modes and a linked HELP reader. The utility displays
version 4.1 on the 4.11 release disk.

## Build

ASM86 assembles `setup.a86` and the local HELP sources. GENCMD sets the
DATA maximum to 64 KiB with `data[x1000]` and emits the final CMD.

The menu passes the topic in DS:DX. HELP copies it within DATA by loading
ES from DS, so the loader has no segment addresses to patch. GENCMD leaves
the unused EXTRA slot empty before STACK. The CDOS loader scans all eight
descriptor slots.
