# SETENV

Native command for Concurrent DOS 4.1. The Makefile builds it with Aztec C
in the small model using `-Ospeed -squeeze`. The loader's `TAIL=KEEP` flag
and the raw command-tail reader preserve the spelling and spacing of values.

```text
SETENV
SETENV NAME
SETENV NAME=value
SETENV NAME=
SETENV [HELP]
```

List all variables, display one, add/replace, or delete respectively. Names
are case-insensitive and always stored uppercase when added or replaced;
values retain case and spaces. For example, `SETENV Temp=Mixed Case` stores
`TEMP=Mixed Case`. Empty values remove variables. The command tail limits
one assignment to 127 characters. SETENV itself adds no quoting or expansion
language; BATCH performs its own substitutions before launching a command.

The owning PCTMP is found through the native process-parent chain. Its private
ms_func selector 0Ah returns the shared environment segment and capacity.
The query does not mutate memory; SETENV uses that pointer for its validated
commit. Unsupported PCTMP versions return an error without a write. PCTMP
reserves 1024 bytes per console; PATH.EXE and DOS programs see the same block
through PSP:002Ch. Changes persist until reboot and are not saved to disk.

Edits are built in a separate buffer. Invalid blocks and insufficient space
cause no writes. This is a shared per-console environment, not a private copy
for each program. Concurrent writers on one console are not locked.

## Implementation and tests

`setenv.c` handles the command tail and console output. `env.c` validates
and edits a bounded snapshot. `native.asm` confines PCTMP discovery and
segmented memory access to the native adapter. The CMD reserves space for
its linked data, both 1 KiB buffers, and a 1 KiB stack.

`make test` validates the CMD header and case-preservation flag and runs
the editor tests with the host compiler. From the repository root,
`make -C commands/setenv test` exercises the built command and DOS PATH on disposable
disks, including replacement, deletion, literal spaces and equals signs,
listing, and an environment larger than 128 bytes.
