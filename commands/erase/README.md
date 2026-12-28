# DOS ERASE

The OEM-source rebuild has the same executable logic and data as 4.11,
except serial-number text. No command-line or behavior change is needed.

`make test` checks for a nonempty executable, the MZ signature and a
zero LINK86 word checksum.
