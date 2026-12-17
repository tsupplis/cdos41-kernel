# SPL.CMD

SPL is the spool queue server. PRINTMGR starts the requested DSP workers
and chains to SPL. SPL detaches its console and waits for messages. It
starts directly at the queue server entry point.

MXSPL serializes client transactions. SPLIN carries requests and SPLOUT
returns replies. The 160-byte message has a 32-byte header and 128 bytes
of data. The server maintains eight submission records, sixteen despooler
records and a four-byte entry for each job number. INDEX.DSP holds saved
job information used during recovery and dispatch.

| Request byte (hex) | Operation |
| --- | --- |
| 00 | Start a job |
| 01 | Append data |
| 02 | Abort a job |
| 03 | Report status |
| 07 | Finish submission |
| 0A | Terminate the spooler |
| 10, 11 | Process a despooler event or status report |

The historical release binary contains the Digital Research C 1.11 small-model runtime.
The OEM SPOOL.C and SPOOLM.C are the PRINTMGR client sources. Its SPLDEF.H
and the DSP sources identify the message fields and request numbers used in
this disassembly. The CODE patch area containing A–D records and the XDOS
wrappers correspond to UTLASM.A86.

## Reconstructed C server

[splc.c](splc.c) is a behavioral reconstruction, not recovered original source.
It uses Aztec C with `-Ospeed -squeeze`, K&R declarations, unsigned bytes and
16-bit words. [splc.h](splc.h) mirrors the relevant layouts from the surviving
DSP/PRINTMGR SPLDEF.H. Startup verifies all eight wire/disk structure sizes.
The local `native.asm` returns the full BDOS status word and obtains the system drive.

The reconstructed C server is the default build and distribution payload:

```sh
make            # Aztec C + assembler + linker -> splc.cmd -> spl.cmd
make check      # C behavior checks
make cbuild     # build the C intermediate splc.cmd only
make check-c     # machine-code behavioral tests under emu2
make check-live  # PRINTMGR/DSP workflows under CDOS in PCE
```

`all` and distribution images use the C-built `spl.cmd`. The C command does not need encoding patches and is not expected to
match the original bytes. The linker reserves 800 bytes of stack in addition
to static data. The current build occupies 5 KiB of DATA, including the stack.

| C routines | Assembly behavior |
| --- | --- |
| `splinit`, `readyin` | Queue setup, INDEX.DSP creation/recovery, stable priority insertion |
| `spstart`, `spdata`, `spfinish` | Eight concurrent submissions, record buffering, ready-job creation |
| `spabort`, `spstatus` | Submission/queued/active cancellation and saved-job enumeration |
| `spevent`, `spreport`, `spsched` | DSP completion/status messages and device dispatch |
| `spsend`, `spstop` | Stale-reply retry/drain and preserve/delete shutdown |

Compatibility details retained include the 254 job numbers plus sentinel,
A-P filename digits, one-way APPEND, six reply attempts before draining stale
SPLOUT data, 64-byte index halves, partial-close FCB flags, and final-record
byte counts without tail padding. A failed spool-data write or close rejects the submission: FINISH returns a
disk error and releases the job without adding it to the index or dispatching
it to a printer.

Defined deviations are bounds checks for malformed job/device requests and
diagnostics for invalid one-way messages, invalid ready/saved-device state,
incompatible layouts, and index create/open failures. The assembly's
out-of-bounds memory accesses are not reproduced.

### Validation

[test/check.py](test/check.py) loads the built `spl.cmd`, including its startup runtime, into [the emu2 harness](test/splcheck.asm). It compares
queue payloads, spool-record writes, index writes, deletions and retry delays.
Twenty-two scenarios cover submission, defaults, length clamping, capacity,
priority/FIFO scheduling, two devices, cancellation, DSP reports, recovery,
job-number wrap, truncated indexes, shutdown and injected errors.
Additional C-only cases check malformed-message guards. This requires Python 3,
NASM and emu2; no Python packages are needed.

[test/live.py](test/live.py) additionally checks eleven screens from real
PRINTMGR/DSP startup, submission, status, reset, restart and termination in PCE.
It requires the normal built system components, GENCCPM, PRINTMGR, DSP, the
system image, PCE/ROMs, mtools and cpmtools. All disk writes go to temporary copies. The test captures CDOS printer 1 at
port 0x378 and verifies all 1,024 output bytes of an exact-block job.

The default system image's 1 KB queue pool cannot start even the original SPL
in this workflow. The live test therefore generates a disposable system with
`qbufsize=800` (hex: 2 KB) and `nqcbs=20` (hex: 32). It validates that system
before booting it and does not change the repository's system configuration
or distribution images. Synthetic tests are not a substitute for testing real
printer hardware or every possible BDOS failure.
