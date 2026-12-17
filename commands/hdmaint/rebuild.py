from pathlib import Path
import sys

if sys.argv[1] == 'merge':
    records = []
    for name in ('lbdos', 'cpmboot3'):
        data = Path(name + '.h86').read_bytes()
        records.append(data.split(b':00000001FF', 1)[0])
    Path('cpmlod.h86').write_bytes(b''.join(records) + b':00000001FF\r\n')
else:
    def raw(name): return Path(name + '.bin').read_bytes()
    primary = raw('pcboot1')
    secondary = raw('cpmboot2')
    fat = raw('pcboot2')
    assert len(primary) == len(secondary) == 640
    assert not any(primary[512:]) and not any(secondary[512:])
    assert not any(fat[:0x7c00]) and len(fat[0x7c00:]) == 640
    cpm = secondary[:512] * 2 + raw('hsetup') + raw('label') + raw('cpmlod')
    assert len(cpm) == 8192
    tertiary = Path('pcboot3.bin').read_bytes()
    assert len(tertiary) == 1280
    bundle = primary[:512] + cpm + fat[0x7c00:] + tertiary.ljust(2048, b'\0')
    assert len(bundle) == 0x2c80
    output = bytearray(Path('h70.raw').read_bytes())
    # BIOS addresses must not introduce loadable groups beyond the file.
    paragraphs = sum(int.from_bytes(output[i+1:i+3], 'little')
                     for i in range(0, 72, 9) if output[i])
    if 128 + 16 * paragraphs > len(output):
        raise ValueError('H70 group lengths exceed the CMD file size')
    start = output.index(b'XTLBL DEFAULT FILE GOES HERE')
    assert output[start+len(bundle):].startswith(b'CPM/DOS SYSTEM TRACKS SHOULD HAVE ENDED BY NOW!')
    output[start:start+len(bundle)] = bundle
    Path('hdmaint.cmd').write_bytes(output)
