#!/usr/bin/env python3
"""Boot disposable media and exercise recovered DOS services with real loaders."""
from pathlib import Path
import os
import shutil
import struct
import subprocess
import tempfile

ROOT = Path(os.environ.get('CDOS_TEST_ROOT', Path(__file__).resolve().parent.parent))


def check():
    with tempfile.TemporaryDirectory(prefix='cdos-pctmp-') as td:
        folder = Path(td)

        def run(*args):
            return subprocess.run(args, cwd=folder, check=True, capture_output=True).stdout

        shutil.copyfile(ROOT / 'tests/work/os.img', folder / 'cdos86.img')
        run('mformat', '-C', '-i', 'fat.img', '-t', '40', '-h', '2', '-n', '8', '-c', '2', '::')
        run('mlabel', '-i', 'fat.img', '::VERIFY')
        boot = (folder / 'fat.img').read_bytes()[:512]
        w = lambda i: int.from_bytes(boot[i:i+2], 'little')
        clusters = (w(19)-w(14)-boot[16]*w(22)-(w(17)*32+w(11)-1)//w(11))//boot[13]
        run('nasm', '-f', 'bin', str(ROOT / 'kernel/rsp3/tests/pctmp_recovery.asm'), '-D', f'FATCLUSTERS={clusters}', '-o', 'recover.com')
        # Deliberately unexecuted signatures: the parent checks the returned
        # CS:IP against these bytes. The EXE has a 32-byte MZ header, no relocs.
        signature = b'\x5a\xa5\xcd\x20'
        (folder / 'child.com').write_bytes(signature)
        header = struct.pack('<14H', 0x5a4d, 36, 1, 0, 2, 0x100,
                             0xffff, 0, 0x1000, 0, 0, 0, 28, 0) + bytes(4)
        (folder / 'child.exe').write_bytes(header + signature)
        for name in ['recover.com', 'child.com', 'child.exe']:
            run('mcopy', '-i', 'fat.img', name, '::')
        # Exercise the root COM loader separately from EXEC in RECOVER.COM.
        for records in (256, 376, 507, 508):
            name = f't{records}.com'
            run('nasm', '-f', 'bin', f'-DRECORDS={records}',
                ROOT / 'kernel/rsp3/tests/comload.asm', '-o', name)
            run('mcopy', '-i', 'fat.img', name, '::')
        run('mmd', '-i', 'fat.img', '::OPENED', '::OTHER')
        (folder / 'saved.dat').write_bytes(b'Q')
        for directory in ['OPENED', 'OTHER']:
            run('mcopy', '-i', 'fat.img', 'saved.dat', '::'+directory+'/SAVED.DAT')
        cfg = (ROOT / 'media/cdos86.cfg').read_text()
        cfg = cfg.replace('driver = "sdl"', 'driver = "null"')
        cfg = cfg.replace('driver      = "sdl:lowpass=5000"', 'driver      = "null"')
        cfg = cfg.replace('file     = "cdostools.img"', 'file     = "fat.img"')
        (folder / 'rom').symlink_to(ROOT / 'media/rom', target_is_directory=True)
        (folder / 'cdos86.cfg').write_text(cfg)
        commands = ['c f000000']

        def enter(line):
            for char in line + '\n':
                key = {':': '+Shift Semicolon -Shift', '=': 'Equal', '\n': 'Return'}.get(char, char)
                commands.extend(['key ' + key, 'c 200000'])

        # 48K has room for 376 whole records after CDOS metadata, PSP and
        # stack. The single-segment limit at 128K permits 507 records.
        cases = [('comsize=48', 'Memory Allocation Size = 48K'),
                 ('b:t256', 'COM LOAD PASS'), ('b:t376', 'COM LOAD PASS'),
                 ('comsize=128', 'Memory Allocation Size = 128K'),
                 ('b:t508', 'Insufficient Memory to Load Program'),
                 ('b:t507', 'COM LOAD PASS')]
        for i, (line, _) in enumerate(cases):
            enter(line)
            commands += ['c 8000000', f'save "load{i}.bin" bin b800:0000 fa0']
        enter('b:recover')
        commands += ['c 4000000']
        for key in ['a', 'b', 'c', 'Return']:
            commands += ['key '+key, 'c 200000']
        commands += ['c 4000000', 'save "result.bin" bin b800:0000 fa0', 'q']
        with (folder / 'pce.log').open('wb') as log:
            subprocess.run(['pce-ibmpc', '-c', 'cdos86.cfg', '-t', 'null', '-g', 'vga'],
                           cwd=folder, input=('\n'.join(commands) + '\n').encode(),
                           stdout=log, stderr=log, timeout=60, check=True)
        for i, (line, expected) in enumerate(cases):
            video = (folder / f'load{i}.bin').read_bytes()
            assert len(video) == 4000, line
            lines = [video[j:j+160:2].decode('cp437').rstrip() for j in range(0, 3840, 160)]
            screen = '\n'.join(lines).rstrip()
            _, echo, result = screen.rpartition('A>' + line + '\n')
            assert echo and expected in result and result.endswith('A>'), (line, screen)
        print('PASS: COM load limits, initial stack, last record and recovery after oversize rejection')
        video = (folder / 'result.bin').read_bytes()
        text = '\n'.join(''.join(chr(v) if 32 <= v < 127 else ' '
                                 for v in video[i:i+160:2]) for i in range(0, 4000, 160))
        assert 'RECOVERY LIVE PASS' in text, text
        for name, content in [('growa.dat', b'Z'), ('growb.dat', b'Y')]:
            run('mcopy', '-i', 'fat.img', '::'+name, name)
            assert (folder / name).read_bytes() == content * (64 * 512), name
        for directory, expected in [('OPENED', b'K'*128), ('OTHER', b'Q')]:
            data = run('mcopy', '-i', 'fat.img', '::'+directory+'/SAVED.DAT', '-')
            assert data == expected, directory
    print('PASS: PCE DOS PSP stub, 50h/51h, real COM/EXE 4B01h loads, entry-point contents, child memory release return to shell; FAT12/CPM geometry, drive restoration, volume-label masks/find-next, zero/bounded console input; interleaved 32-KiB FAT file growth; FCB close after CHDIR (written/unwritten), restored directory and both files verified byte-for-byte')


if __name__ == '__main__':
    check()
