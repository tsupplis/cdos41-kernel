#!/usr/bin/env python3
"""Compare OEM/imported SDIR on disposable CP/M and FAT12 floppies in PCE.

Requires PCE, mtools and cpmtools. The OEM binary is an executable oracle,
not a source/build dependency. Expected differences are documented beside
assertions; released images and host filesystems are never edited.
"""
from pathlib import Path
import re
import contextlib
import shutil
import subprocess
import tempfile
import time
from test_alias import ROOT, MEDIA, run

PROMPT = 'Press any key to continue...'


def run_commands(folder, cases):
    """Advance PCE until each submitted command has echoed and returned to A>."""
    keys = {' ': 'Space', ':': '+Shift Semicolon -Shift', '.': 'Period',
            '[': 'LeftBracket', ']': 'RightBracket', ',': 'Comma', '=': 'Equal',
            '*': '+Shift 8 -Shift', '?': '+Shift Slash -Shift', '\\': 'Backslash',
            '(': '+Shift 9 -Shift', ')': '+Shift 0 -Shift'}
    with (folder/'pce.log').open('wb') as log, subprocess.Popen(
            ['pce-ibmpc', '-c', 'cdos86.cfg', '-t', 'null', '-g', 'vga'],
            cwd=folder, stdin=subprocess.PIPE, stdout=log, stderr=log, text=True) as pce:
        def send(text):
            pce.stdin.write(text + '\n')
            pce.stdin.flush()

        def wait_prompt(label, echo):
            snap = folder/(label + '.bin')
            deadline = time.monotonic() + 30
            screen = ''
            while time.monotonic() < deadline:
                snap.unlink(missing_ok=True)
                send(f'c 40000\nsave "{snap.name}" bin b800:0000 fa0')
                while not snap.exists() or snap.stat().st_size != 4000:
                    if pce.poll() is not None or time.monotonic() >= deadline:
                        raise AssertionError(f'PCE stopped responding at {label}: {screen}')
                    time.sleep(.002)
                chars = snap.read_bytes()[:3840:2].decode('cp437')
                screen = '\n'.join(chars[i:i+80].rstrip() for i in range(0, 1920, 80)).rstrip()
                if (not echo or 'a>' + echo.lower() + '\n' in screen.lower()) and screen.endswith('A>'):
                    return
            raise AssertionError(f'Missing shell prompt after {echo!r}: {screen}')

        try:
            wait_prompt('boot', '')
            times = {}
            for label, text in cases:
                start = time.monotonic()
                send('\n'.join(f'key {keys.get(char, char)}\nc 18000' for char in text)
                     + '\nkey Return')
                wait_prompt(label, text)
                times[label] = time.monotonic() - start
            send('q')
            assert pce.wait(timeout=10) == 0
        finally:
            if pce.poll() is None:
                pce.kill()
    pairs = [times[key] + times['N'+key[1:]] for key in times if key.startswith('O')]
    print(f'{len(pairs)} SDIR pairs: {sum(pairs):.1f}s in guest sessions, '
          f'slowest pair {max(pairs):.2f}s', flush=True)


@contextlib.contextmanager
def disposable_workspace():
    folder = tempfile.mkdtemp(prefix='cdos-sdir-')
    try:
        yield folder
    except BaseException:
        print('SDIR diagnostics retained in', folder, flush=True)
        raise
    else:
        shutil.rmtree(folder)


def check():
    for tool in ('pce-ibmpc', 'mformat', 'mcopy', 'mmd', 'mattrib', 'cpmcp', 'cpmrm'):
        assert shutil.which(tool), f'{tool} is required'
    with disposable_workspace() as td:
        folder = Path(td)
        (folder / 'rom').symlink_to(MEDIA / 'rom', target_is_directory=True)
        def command(*args):
            return run(*args, cwd=folder)
        shutil.copyfile(MEDIA / 'diskdefs', folder / 'diskdefs')
        shutil.copyfile((MEDIA.parent/'tests/work/os.img'), folder / 'cdos86.img')
        command('mformat', '-C', '-i', 'fat.img', '-t', '40', '-h', '2', '-n', '8', '-c', '2', '::')
        command('mcopy', '-i', 'fat.img', str(ROOT / 'commands/putget/put.cmd'), '::put.cmd')
        command('mcopy', '-i', 'fat.img', str(ROOT / 'commands/putget/rdr.cmd'), '::rdr.cmd')
        for src, name in [(ROOT / 'base/sdir.cmd', 'OSDIR.CMD'),
                          (ROOT / 'commands/sdir/sdir.cmd', 'NSDIR.CMD')]:
            command('mcopy', '-i', 'fat.img', str(src), '::' + name)
        fixtures = {'FZERO.TXT': b'', 'FONE.TXT': b'hello\r\n\x1a',
                    'FRO.TXT': b'read only\r\n', 'XSYS.TXT': b'system\r\n',
                    'XPLAIN.TXT': b'plain', 'XHIDDEN.TXT': b'hidden\r\n',
                    'KEYS.DAT': b'\r' * 32, 'STOP.DAT': b'\x03'}
        for i in range(30):
            fixtures[f'P{i:02}.TXT'] = b'paging fixture\r\n'
        for name, data in fixtures.items():
            (folder / name).write_bytes(data)
            command('mcopy', '-i', 'fat.img', name, '::' + name)
        for flag, name in [('+r', 'FRO.TXT'), ('+s', 'XSYS.TXT'), ('+h', 'XHIDDEN.TXT')]:
            command('mattrib', '-i', 'fat.img', flag, '::' + name)
        for name in ('FDIR1', 'FDIR2'):
            command('mmd', '-i', 'fat.img', '::' + name)
        command('mcopy', '-i', 'fat.img', 'FONE.TXT', '::FDIR1/CHILD.TXT')
        # CP/M fixtures: both a normal user and a nonzero user, plus RO.
        logical = folder / 'logical.img'
        twist = str(ROOT / 'tools/pack_floppy_order.py')
        command('python3', twist, 'untwist', 'cdos86.img', str(logical))
        # Leave room for three fixture files on the disposable boot copy.
        # ED is not used by this regression; distributed images are untouched.
        command('cpmrm', '-f', 'ccpm86-320', str(logical), '0:ED.CMD')
        for name, user in [('FONE.TXT', 0), ('FRO.TXT', 0), ('FONE.TXT', 1)]:
            command('cpmcp', '-f', 'ccpm86-320', str(logical), str(folder / name), f'{user}:' + name)
        disk = bytearray(logical.read_bytes())
        for at in range(4096, 6144, 32):
            if disk[at] == 0 and disk[at+1:at+12] == b'FRO     TXT':
                disk[at+9] |= 0x80
        logical.write_bytes(disk)
        command('python3', twist, 'twist', str(logical), 'cdos86.img')
        cfg = (MEDIA / 'cdos86.cfg').read_text().replace('driver = "sdl"', 'driver = "null"')
        cfg = cfg.replace('driver      = "sdl:lowpass=5000"', 'driver      = "null"')
        cfg = cfg.replace('file     = "cdostools.img"', 'file     = "fat.img"')
        (folder / 'cdos86.cfg').write_text(cfg)
        cases = [('', 'b:f*.*'), ('full', 'b:f*.*'), ('size', 'b:f*.*'),
                 ('date', 'b:f*.*'), ('dir', 'b:f*.*'), ('sys', 'b:x*.*'),
                 ('ro', 'b:f*.*'), ('rw', 'b:f*.*'), ('attrib', 'b:f*.*'),
                 ('nosort', 'b:f*.*'), ('sort', 'b:f*.*'), ('xfcb', 'b:f*.*'),
                 ('nonxfcb', 'b:f*.*'), ('user=0', 'b:f*.*'),
                 ('user=all', 'b:f*.*'), ('user=(0,1)', 'a:f*.*'),
                 ('g0', 'b:f*.*'), ('drive=b', 'f*.*'), ('disk=b', 'f*.*'),
                 ('length=5,ff', 'b:f*.*'), ('exclude', 'b:*.*'),
                 ('nonsense', 'b:f*.*'), ('length=4', 'b:f*.*'),
                 ('short', 'b:f*.*'), ('help', 'b:f*.*'),
                 ('', 'a:f*.*'), ('ro', 'a:f*.*'), ('', 'b:x*.*'), ('dir sys', 'b:x*.*')]
        commands = []
        for i, (option, spec) in enumerate(cases):
            tail = f' [{option}]' if option else ''
            for variant in ('O', 'N'):
                commands.append((f'{variant}{i}', f'b:put [b:{variant}{i}.txt] b:{variant.lower()}sdir.cmd {spec}{tail}'))
        for label, options, keysfile in [('page', 'page', 'keys'),
                                          ('nopage', 'page,nopage', 'keys'),
                                          ('stop', 'page', 'stop')]:
            commands.append((label, f'b:rdr [b:{keysfile}.dat,b:{label}.txt] b:nsdir.cmd b:p*.* [{options}]'))
        # A single matching entry ends at SDIR's line counter 5. Exercise
        # both sides of the totals-page boundary with and without a directory.
        boundaries = [('FONE.TXT', 8, True), ('FONE.TXT', 9, False),
                      ('FDIR1', 9, True), ('FDIR1', 10, False)]
        for i, (name, length, _) in enumerate(boundaries):
            commands.append((f'edge{i}', f'b:put [b:edge{i}.txt] b:nsdir.cmd b:{name.lower()} [length={length},ff]'))
        run_commands(folder, commands)
        def capture(label):
            screen = (folder / (label + '.bin')).read_bytes()
            lines = [''.join(chr(c) if 32 <= c < 127 else ' ' for c in screen[i:i+160:2]).strip()
                     for i in range(0, 3840, 160)]
            assert [s for s in lines if s][-1] == 'A>', (label, lines)
            command('mcopy', '-o', '-i', 'fat.img', '::'+label+'.txt', str(folder / (label+'.txt')))
            return (folder / (label+'.txt')).read_bytes().rstrip(b'\x00\x1a').decode('ascii')
        def normalize(text, legacy=False):
            # 4.11 prints year-1900 with a single tens character: 2026 -> <6.
            # Normalize only that malformed original year, not rebuilt output.
            if legacy:
                text = re.sub(r'/([:;<=>?])([0-9])(?= )',
                              lambda m: '/' + f'{((ord(m[1])-48)*10+int(m[2])) % 100:02d}', text)
            # PUT creates a new log before each scan: physical dir usage differs
            # by one. DOS directory markers/counts are deliberate improvements.
            lines = [s for s in text.splitlines() if 'FDIR1' not in s and 'FDIR2' not in s]
            text = '\n'.join(lines)
            text = re.sub(r'Files Found =\s*\d+(\nDirectories     =\s*\d+)?', 'Files Found = #', text)
            return re.sub(r'(Used/Max Dir Entries For Drive .:)\s*\d+/', r'\1 #/', text)
        for i, (option, spec) in enumerate(cases):
            old, new = capture('O'+str(i)), capture('N'+str(i))
            # The OEM treats FAT HIDDEN as ordinary. Check each selection
            # against the fixture, including its totals, on both versions.
            if spec == 'b:x*.*':
                names = {'XPLAIN', 'XHIDDEN', 'XSYS'}
                expected = {
                    '': (names, {'XPLAIN'}),
                    'sys': ({'XSYS'}, {'XHIDDEN', 'XSYS'}),
                    'dir sys': (names, names),
                }
                for listing, wanted in zip((old, new), expected[option]):
                    assert set(re.findall(r'^(X\w+) +TXT +', listing, re.M)) == wanted, listing
                    assert re.search(rf'Files Found = +{len(wanted)}\b', listing), listing
                if 'XHIDDEN' in new:
                    assert re.search(r'XHIDDEN +TXT +1k +1 Hid ', new), new
            elif option == 'short':
                assert 'Illegal Option' in old and 'Illegal Option' not in new, new
                assert ':\\FDIR1' in new and ':\\FDIR2' in new, new
                for name in ('FZERO', 'FONE', 'FRO'):
                    assert name in new, new
            elif option == 'help':
                assert 'Illegal Option' in old and 'SDIR [options]' in new, new
                assert 'SHORT' in new and 'PAGE NOPAGE HELP' in new, new
            elif option == 'size':
                assert new.count('<DIR>') == 2 and 'Files Found =    3' in new, new
                assert 'Directories     =      2' in new.splitlines(), new
                for name in ('FZERO', 'FONE', 'FRO'):
                    assert name in new, new
            else:
                assert normalize(old, legacy=True) == normalize(new), (option, spec, old, new)
                if spec == 'b:f*.*' and option in ('', 'full', 'date', 'dir', 'rw', 'attrib', 'nosort', 'sort', 'user=0', 'user=all', 'g0', 'length=5,ff', 'xfcb'):
                    assert new.count('<DIR>') == 2, (option, new)
                    assert 'Directories     =      2' in new.splitlines(), (option, new)
                if spec.startswith('a:'):
                    assert '<DIR>' not in new, new
        for i, (name, length, new_page) in enumerate(boundaries):
            listing = capture(f'edge{i}')
            before, totals = listing.split('Total Bytes')
            tail = before.rsplit(name.split('.')[0], 1)
            assert len(tail) == 2 and ('\f' in tail[1]) == new_page, (name, length, listing)
            assert '\f' not in totals and 'Total 1k Blocks' in totals, listing
            assert ('Directories     =      1' in totals.splitlines()) == (name == 'FDIR1'), listing
            if name == 'FDIR1':
                rows = (listing[listing.index('Total Bytes'):]).splitlines()[:3]
                fields = [re.search(r'= +(\d+)', row) for row in rows]
                assert all(fields) and len({field.end(1) for field in fields}) == 1, rows
        page, nopage, stop = capture('page'), capture('nopage'), capture('stop')
        assert PROMPT in page and 'P29' in page, page
        assert PROMPT not in nopage and 'P29' in nopage, nopage
        assert PROMPT in stop and 'P29' not in stop, stop
        print(f'PASS: SDIR {len(cases)} 4.11/rebuilt comparisons on CP/M/FAT12, directories, options, SHORT/HELP, paging/disable/Ctrl-C; disposable images only')


if __name__ == '__main__':
    check()
