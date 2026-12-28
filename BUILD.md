# Building Concurrent DOS 4.1

Run `make` from the repository root to build the commands, both kernel
profiles and ten distribution disks. Use `make kernel` to prepare a working
system for command tests without building release disks. Run `make test`
for regression and `make dist` for the binary distribution.

## Root targets

The [root Makefile](Makefile) orders the builds. Each component owns the
outputs in its directory. All inputs come from this checkout or the host
toolchain.

| Target | Build order | Outputs |
| --- | --- | --- |
| `make commands` | Visit the 62 entries in [SUBDIRS](commands/Makefile) in order | Local CMD, COM and EXE files, the indexed help file and disk boot stages |
| `make kernel` | Commands → CON → RSP1 → RSP2 → RSP3 → SYSGEN → private disks | `kernel/sysgen/ccpm.sys`, `kernel/sysgen/ccpmfidd.sys` and five files in `kernel/tests/work/` |
| `make`, `make all`, `make media` | Kernel build → [media](media/Makefile) | Two blank templates, eight 320 KiB disks and two 1,440 KiB disks in `media/` |
| `make dist` | `all` → copy disks to the root → archive and check ZIP integrity | Ten root disk copies and `disks.zip` with the disks, both licenses, README, CCP, BATCH and patch notes |
| `make xios-alt` | Assemble and link the alternative XIOS independently | `kernel/xios/cpxios.con` |
| `make test` | Build commands, check project structure and shared path definitions, then test kernel, commands and integration in order | Terminal results. The kernel retains its reusable disks and PCE configuration. |
| `make clean` | Clean integration, commands, kernel, alternate XIOS, media and distribution | Removes the generated outputs owned by those targets |

## Project structure and dependencies

| Owner | Published outputs and consumers |
| --- | --- |
| [commands/](commands/Makefile) | Each command directory builds its own programs. [HELP](commands/help/Makefile) provides `help.cmd` to [HELPHLP](commands/helphlp/Makefile), which runs it under emu2 to build `help.hlp`. |
| [DSKMAINT](commands/dskmaint/Makefile) | Builds `bootsect.bin`, `loader.bin`, `dosbootx.bin` and `boottrack.bin`. [DFORM](commands/dform/Makefile) converts boot stages to assembler includes. Kernel and media use the local boot stages to prepare disks. |
| [kernel/con/](kernel/con/Makefile) | Builds BDOS, CIO, MEM, RTM, SUP, SYSDAT and XIOS. The production XIOS is assembled from the modules under `kernel/con/xios/`. |
| [RSP1](kernel/rsp1/Makefile), [RSP2](kernel/rsp2/Makefile), [RSP3](kernel/rsp3/Makefile) | Supply PIN, CLOCK, PCTMP and CONFID to SYSGEN. |
| [kernel/sysgen/](kernel/sysgen/Makefile) | Stages the declared CON and RSP modules separately for each run of [GENCCPM](commands/genccpm/Makefile) under emu2. `genccpm.in` excludes CONFID. `genfidd.in` retains it. |
| [kernel/](kernel/Makefile) | Builds the reusable boot fixtures described below. Media takes the standard system file directly from SYSGEN. |
| [media/](media/Makefile) | Owns release payload lists, `diskdefs`, PCE machine configuration and ROMs. Its disk recipes combine local builds with supplied files from `base/`, `extra/` and `dev/`. |
| [tools/](tools/README.md) | Local packaging utilities for disk geometry, boot sectors and track order. |
| [tests/](tests/Makefile) | Integration fixtures, guest expectations and emulator tests, including the `816/` processor cases and `retcode108/` return-code probes. |
| `<component>/tests/` | Local test sources, expected results and optional fixture Makefile. The component owns its disposable `tests/work/`. |

For a local rebuild, run the component's default target. Rebuild consumers
from the root. For example, `make kernel` regenerates both systems after a
GENCCPM change and `make media` refreshes their distribution consumers.
HELPHLP can request a missing HELP executable and DFORM can refresh the
DSKMAINT boot stages. The PL/I INITDIR alternative is outside the release
list. Use `make -C commands/initdir.pli clean` for its local build outputs.

## Host tools

Make the [cpm86-crossdev](https://github.com/tsupplis/cpm86-crossdev)
tools available on `PATH`. The Makefiles specify the individual tool names.

| Use | Dependencies |
| --- | --- |
| Programs and kernel | Make, Unix utilities, `unix2dos`, CP/M-86 and PC development tools, Intel ASM86 and PL/M-86, Digital Research PL/I, Aztec C and emu2 |
| Boot stages and disk construction | `h862bin` from cpm86-cmdtools, `bin2asm`, cpmtools and Python 3 for the local packaging tools |
| Distribution | `zip` and `unzip` |
| Tests | Depending on the suite, a host C compiler, `nm`, NASM, Python 3, mtools, emu2 and PCE (`pce-ibmpc`) |

## Test targets

Run `make test` from a clean checkout or `make kernel` before running a
standalone live suite. The production programs and distribution disks do
not consume test results. No release disk is needed for command or kernel
tests.

The kernel prepares `blank.raw` in logical sector order and `blank.img` in
physical order. It installs the standard system on `os.img` and the CONFID
profile on `fidd.img`. The private `pce.cfg` retains the machine and ROM
settings from `media/cdos86.cfg` and assigns the suite's writable copies
`os.img` and `data.img` to drives A and B.

Shared command tests require `kernel/tests/work/os.img` and also exercise
`os-native.img` when the kernel supplies one. CDOS supplies only the standard
image for these tests. The dedicated FIDD validation boots `fidd.img` with
a missing driver and four driver sizes. The suite uses its own memory probe.

Root `make test` runs RUN80 on 8088, V20 and V30 with the standard
`os.img` only. The [816 rules](tests/816/run80.mk) select the three cases.
The [PCE runner](tests/816/test_pce.py) uses the kernel's `pce.cfg` and a
private disk pair under `tests/work/` for each case. The 8088 checks the
unsupported-CPU diagnostic. The NEC processors execute 8080 programs.
The [guest checks](tests/816/test_816.py) verify RUN80 against the local
build and use the standard system file and `kernel/con/squid.sym` to
check console switching and guest counts.

| Target | Scope |
| --- | --- |
| `make -C kernel test` | Build the kernel from prepared command inputs and verify CON, all three RSP directories, both system layouts and disk sizes. |
| `make -C commands test` | Visit each production command directory and the separate PL/I INITDIR implementation. |
| `make -C commands/genccpm test` | Exercise missing-module diagnostics under emu2 and verify that no system is emitted. |
| `make -C commands/fm test` | Run host tests and dependency checks, then exercise file operations in PCE. |
| `make -C tests test` | Build private integration fixtures and run processor, disk, graphics, shell, DOS compatibility and FIDD checks. Use `make -C tests clean` after a direct invocation. |
| `make -C media test` | After `make`, compare the ten release disks with their declared inputs and check boot data and padding. |
| `make -C kernel/xios test` | Inspect the independently built alternative XIOS. |

Each component exposes one `test` target. Host checks and emu2 cover cases
that do not require a live kernel. PCE runs hardware and guest interactions.
When a suite has a nested Makefile, the parent runs its default build,
`test` and `clean`, preserving a failing status. The root follows the same
sequence for integration tests.

### Shared integration rules

The [integration Makefile](tests/Makefile) supplies the fixture lists,
guest messages and case selections to [integration.mk](tests/integration.mk).
The shared rules run the XIOS unit checks under emu2 before the live
graphics cases. PCE uses the kernel configuration and a separate writable
disk pair for each run. Make compares the physical disks after DCOPY and
DCOMP. Only the dedicated FIDD test uses the alternate boot image.

| Group | CDOS inputs and coverage |
| --- | --- |
| Graphics | Six adapters, three DOS 40-column cases and two Hercules cases on the standard system |
| EXE loading | H00–H17 plus H18–H20 for the MZ last-page value 4, with a COM recovery check per batch |
| WMENU | One-based window numbering and WMENU on a disposable FAT12 disk |
| Disk commands | FAT12 copies at 360, 720, 1,200 and 1,440 KiB and separate DOS BIOS boundary probes |

The command Makefile keeps the production build ordered. Its `test`
target schedules one suite per directory, including PL/I INITDIR.
The default is serial. Parallel jobs each start their own emulators.

The root records checksums of the built commands, kernel files and private
disks before running command and integration tests. A changed or missing
file fails the suite and the comparison shows its path. The temporary
lists are removed with the integration work directory.
