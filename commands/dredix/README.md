# DREDIX for Concurrent DOS 4.1

Build with `make`. The Makefile uses Aztec C and the `.asm` console adapters.
The `.a86`, `.sub` and `.inp` files document the original CDOS build.

## Editor data

`help.edx` supplies the editor's help screens; `lsn.edx` supplies its
interactive lessons. These data files are kept beside the DREDIX
sources and packaged on the same image as DREDIX.CMD. They are independent
of the system HELP.HLP database. Select that disk as the current drive when
using the editor data; the existing editor searches the current drive, then A:.

If a file only partly loads, Alt-W refuses to overwrite an existing file. Use Alt-F to choose an unused filename and Alt-W to save the text that fit. Reopen the saved copy to edit and save it normally.
