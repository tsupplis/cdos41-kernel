"""Size SETENV's data group from the Aztec linker's hexadecimal byte counts."""
import re
import subprocess
import sys

# Croot uses no heap. Keep the 1 KiB stack of the original native command.
# Include uninitialized storage, which occupies memory but has no file bytes.
match = re.search(r'^Code:\s*[0-9a-f]+\s+Data:\s*([0-9a-f]+)\s+Udata:\s*([0-9a-f]+)\b',
                  sys.stdin.read(), re.IGNORECASE | re.MULTILINE)
if not match:
    sys.exit('Missing Aztec data sizes in link output')
size = sum(int(field, 16) for field in match.groups()) + 1024
size = (size + 15) & ~15  # CMD allocations use 16-byte paragraphs.
if size > 65536:
    sys.exit('SETENV data and stack exceed one segment')
cmdmod, filename = sys.argv[1:]
subprocess.run([cmdmod, '-n', f'{size:x}', '-m', f'{size:x}', filename, '1'], check=True)
