"""Compare OEM and rebuilt commands in disposable CDOS/PCE sessions."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import shutil
import subprocess
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
TOOLS = {'eraq': 'era/eraq.cmd', 'pip': 'pip/pip4.cmd',
         'path': 'path/path.cmd', 'date': 'datetime/date.exe'}
CLI = ['chset', 'eraq', 'pip', 'dsp', 'printmgr', 'path', 'date']
KEYS = {' ': 'Space', ':': '+Shift Semicolon -Shift', ';': 'Semicolon',
        '.': 'Period', '[': 'LeftBracket', ']': 'RightBracket', '=': 'Equal',
        ',': 'Comma', '+': '+Shift Equal -Shift', '/': 'Slash',
        '*': '+Shift 8 -Shift', '\\': 'Backslash'}

# Choose U.K. keyboard on the English installation, then leave setup.
N_SETTINGS = [('b:', []), ('n', []), ('', ['Return']), ('', ['Return']),
              ('', ['Space', 'Return']), ('', ['Esc'])]

# Each step sends a shell command, optional interactive keys and saves the screen.
# A blank command continues inside the application.
CASES = {
    'n-save': N_SETTINGS + [('', ['Return'])],
    'n-discard': N_SETTINGS + [('', ['Esc'])],
    'cli': [
        ('b:chset b:sample.cmd', []), ('b:chset b:sample.cmd [shared=on]', []),
        ('b:chset b:sample.cmd [8087=opt,suspend=on]', []),
        ('b:chset b:sample.cmd [shared=off,shared=on]', []),
        ('b:chset b:sample.cmd', []), ('b:chset b:missing.cmd', []),
        ('b:eraq b:keep.txt', ['n']), ('b:eraq b:gone.txt', ['y']),
        ('b:eraq b:missing.txt', []), ('b:pip b:out.txt=b:keep.txt[v]', []),
        ('b:pip b:joined.txt=b:keep.txt,b:keep.txt', []),
        ('b:pip b:none.txt=b:missing.txt', []), ('b:dsp', []), ('b:dsp', []),
        ('b:printmgr badoption', []), ('b:printmgr', []),
        ('b:printmgr status', []), ('b:path b:\\alpha;b:\\beta', []),
        ('b:path', []), ('b:path ;', []), ('b:path', []),
        ('b:date 12/31/1999', []), ('b:date', ['Return']), ('b:pip', []), ('', ['Return'])],
    'copymenu': [('b:', []), ('copymenu', []),
                 ('', list('missing') + ['Return']), ('', ['Esc'])],
    'window-full': [('b:', []), ('window write n=1 type=setup file=b:saved.sub', [])],
    'copymenu-full': [('b:', []), ('copymenu menu.dat copied.dat main', []),
                      ('', ['Space'])],
    'copymenu-short': [('b:', []), ('copymenu short.dat copied.dat main', []),
                       ('', ['Space'])],
    'editmenu-short': [('b:', []), ('editmenu short.dat', ['F3']),
                       ('', list('main') + ['Return']), ('', ['Space', 'Esc', 'Esc'])],
    'copymenu-file': [('b:', []), ('copymenu menu.dat copied.dat main', [])],
    'editmenu-new': [('b:', []), ('editmenu menu.dat', ['F2']),
        ('', list('review') + ['Return']), ('', ['z', 'F10']), ('', ['F10']),
        ('', ['Return']), ('', ['F3']), ('', list('review') + ['Return']),
        ('', ['Esc'])],
    'editmenu-file': [('b:', []), ('editmenu menu.dat', ['F3']),
        ('', list('main') + ['Return']), ('', ['z', 'F10']), ('', ['F10']),
        ('', ['Return']), ('', ['Esc'])],
    'editmenu': [('b:', []), ('editmenu', []), ('', ['F1']),
                 ('', list('sample')), ('', ['Esc']), ('', ['Esc'])],
    'dredix': [('b:', []), ('dredix keep.txt', []), ('', list('xyz')),
               ('', ['+Alt w -Alt']), ('', ['+Alt h -Alt']), ('', ['Space'])],
    'dredix-io': [
        ('b:', []), ('dredix lines.txt', []), ('', ['+Alt w -Alt']),
        ('', ['+Alt x -Alt']), ('dredix busy.txt', []), ('', ['x', '+Alt w -Alt']),
        ('', ['+Alt x -Alt', 'y', 'Return']), ('dredix huge.txt', []),
        ('', ['Space']), ('', ['+Alt w -Alt']),
        ('', ['+Alt f -Alt'] + list('copy.txt') + ['Return', '+Alt w -Alt']),
    ],
    'function': [('b:function', []), ('', ['Return']), ('', ['F2']), ('', ['Esc'])],
    'help': [('b:', []), ('help', []), ('', list('dir') + ['Return']),
             ('', ['Esc']), ('', ['Esc'])],
    'batch': [('b:', []), ('batch test', [])],
}


def session(work, group, variant):
    folder = work / (group + '-' + variant)
    folder.mkdir()
    (folder / 'rom').symlink_to(ROOT / 'media/rom', target_is_directory=True)

    def run(*args):
        return subprocess.run(args, cwd=folder, capture_output=True, check=True)

    def put(path, name):
        run('mcopy', '-i', 'fat.img', str(path), '::' + name)

    shutil.copyfile(ROOT / 'tests/work/os.img', folder / 'cdos86.img')
    config = (ROOT / 'media/cdos86.cfg').read_text()
    config = config.replace('driver = "sdl"', 'driver = "null"')
    config = config.replace('sdl:lowpass=5000', 'null').replace('cdostools.img', 'fat.img')
    (folder / 'cfg').write_text(config)
    run('mformat', '-C', '-i', 'fat.img', '-t', '40', '-h', '2', '-n', '8', '-c', '2', '::')
    for name in CLI if group == 'cli' else [group.split('-')[0]]:
        filename = name + ('.exe' if name == 'date' or (name == 'path' and variant == 'original') else '.cmd')
        binary = ROOT / 'base' / filename if variant == 'original' else (
            ROOT / 'commands' / TOOLS.get(name, name + '/' + filename))
        put(binary, filename)
    for name in ('help.edx', 'lsn.edx'):
        put(ROOT / 'commands/dredix' / name, name)
    if group in ('n-save', 'n-discard'):
        put(ROOT / 'kernel/sysgen/ccpm.sys', 'ccpm.sys')
        put(ROOT / 'base/national.msg', 'national.msg')
    elif group != 'dredix-io':
        for name in ('menu.dat', 'hdmenu.dat', 'fdmenu.dat', 'term.dat', 'national.msg', 'index.dsp'):
            put(ROOT / 'base' / name, name)
        put(ROOT / 'commands/helphlp/help.hlp', 'help.hlp')
        put(ROOT / 'base/rmdir.cmd', 'sample.cmd')
        for name, data in [('keep.txt', b'line one\r\nline two\r\n\x1a'), ('gone.txt', b'g\r\n'),
                           ('test.bat', b'USER\r\nDIR B:KEEP.TXT\r\n\x1a')]:
            (folder / name).write_bytes(data)
            put(folder / name, name)

    if group.endswith('-short'):
        # Keep the directory and record header, but truncate MAIN's screen.
        short = (ROOT / 'base/menu.dat').read_bytes()[:1152]
        (folder / 'short.dat').write_bytes(short)
        put(folder / 'short.dat', 'short.dat')

    if group == 'dredix-io':
        for name, data in [
            ('lines.txt', b'a'*253 + b'\r\n' + b'b'*254 + b'\r\n' + b'c'*255 + b'\r\nlast\x1a'),
            ('busy.txt', b'original\r\n\x1a'),
            ('huge.txt', (b'abcde'*19 + b'\r\n')*700 + b'END-OF-FILE\r\n\x1a'),
        ]:
            (folder/name).write_bytes(data)
            put(folder/name, name)
        run('mmd', '-i', 'fat.img', '::busy.bak')

    if group == 'copymenu-full':
        # Leave exactly eight records for the existing empty menu directory.
        empty = b' ' * 800 + bytes(224)
        (folder / 'copied.dat').write_bytes(empty)
        put(folder / 'copied.dat', 'copied.dat')
    if group == 'window-full':
        previous = b"Previous window settings" * 24
        (folder / 'saved.sub').write_bytes(previous)
        put(folder / 'saved.sub', 'saved.sub')
    if group in ('copymenu-full', 'window-full'):
        listing = run('mdir', '-i', 'fat.img', '::').stdout
        free = int(b''.join(listing.split(b'bytes free')[0].splitlines()[-1].split()))
        (folder / 'fill.dat').write_bytes(bytes(free))
        put(folder / 'fill.dat', 'fill.dat')

    commands = ['c f000000']

    def key(k):
        commands.extend(['key ' + KEYS.get(k, k), 'c 200000'])

    for index, (cmd, reply) in enumerate(CASES[group]):
        if cmd:
            if group == 'cli':
                for k in ['c', 'l', 's', 'Return']:
                    key(k)
            for k in cmd:
                key(k)
            key('Return')
        commands.append('c 4000000')
        for k in reply:
            key(k)
        settle = 'c 40000000' if group == 'dredix-io' and index in (7, 10) else 'c 3000000'
        commands.extend([settle, f'save "s{index}.bin" bin b800:0000 fa0'])
    with (folder / 'log').open('wb') as log:
        emulator = ['pce-ibmpc', '-c', 'cfg', '-t', 'null', '-g', 'vga']
        if group == 'dredix-io':
            # FAT writes on the emulated floppy can span several monitor steps.
            # Wait for the editor to complete or report an error before ejecting.
            proc = subprocess.Popen(emulator, cwd=folder, stdin=subprocess.PIPE, stdout=log, stderr=log)
            try:
                def send(lines):
                    proc.stdin.write(('\n'.join(lines)+'\n').encode())
                    proc.stdin.flush()
                send(commands)
                deadline = time.monotonic() + 180
                index = len(CASES[group])-1
                frame = folder / f's{index}.bin'
                poll = 0
                while time.monotonic() < deadline:
                    if proc.poll() is not None:
                        raise AssertionError('Emulator exited before save finished')
                    if frame.exists() and frame.stat().st_size == 4000:
                        data = frame.read_bytes()
                        if b'Writing COPY.TXT' not in data[::2]:
                            (folder/f's{index}.bin').write_bytes(data)
                            break
                        poll += 1
                        frame = folder / f'write{poll}.bin'
                        send(['c 4000000', f'save "{frame.name}" bin b800:0000 fa0'])
                    time.sleep(0.05)
                else:
                    raise AssertionError('Timed out waiting for COPY.TXT save')
                # A successful salvage must not re-enable overwriting the
                # source, even when reselected using its drive-qualified name.
                commands.clear()
                for k in ['+Alt f -Alt', *'b:huge.txt', 'Return', '+Alt w -Alt']:
                    key(k)
                send(commands + ['c 4000000', 'save "again.bin" bin b800:0000 fa0', 'q'])
                assert proc.wait(timeout=30) == 0
                assert b'Incomplete load' in (folder/'again.bin').read_bytes()[::2]
            finally:
                proc.stdin.close()
                if proc.poll() is None:
                    proc.kill()
                    proc.wait()
        else:
            subprocess.run(emulator, cwd=folder, input=('\n'.join(commands+['q'])+'\n').encode(),
                           stdout=log, stderr=log, timeout=450, check=True)
    assert 'unknown key:' not in (folder/'log').read_text(errors='replace')
    screens = []
    for index in range(len(CASES[group])):
        frame = (folder / f's{index}.bin').read_bytes()
        screen = '\n'.join(frame[j:j+160:2].decode('cp437').rstrip() for j in range(0,3840,160)).strip()
        (folder / f's{index}.txt').write_text(screen)
        screens.append(screen)
    if group == 'window-full':
        assert 'Error writing file, check disk.' in screens[1], screens[1]
        run('mcopy', '-i', 'fat.img', '::saved.sub', 'after.sub')
        assert (folder / 'after.sub').read_bytes() == previous
        names = run('mdir', '-b', '-i', 'fat.img', '::').stdout.lower()
        assert b'saved.w$' not in names and b'saved.b$' not in names

    if group == 'copymenu-full':
        assert "Can't Write Destination Menu" in screens[1], screens[1]
        run('mcopy', '-i', 'fat.img', '::copied.dat', 'saved.dat')
        assert (folder / 'saved.dat').read_bytes() == empty

    if group == 'editmenu-new':
        run('mcopy', '-i', 'fat.img', '::menu.dat', 'saved.dat')
        data = (folder / 'saved.dat').read_bytes()
        assert data[16:24] == b'REVIEW  ', data[:24]
        record = int.from_bytes(data[804:806], 'little') * 128
        assert record >= (ROOT / 'base/menu.dat').stat().st_size
        assert 'z' in screens[7].lower().splitlines()[0], screens[7]

    if group.endswith('-short'):
        run('mcopy', '-i', 'fat.img', '::short.dat', 'after.dat')
        assert (folder / 'after.dat').read_bytes() == short
        if group == 'copymenu-short':
            run('mcopy', '-i', 'fat.img', '::copied.dat', 'saved.dat')
            assert (folder / 'saved.dat').read_bytes()[:800] == b' ' * 800
        else:
            assert 'Cannot read menu' in screens[2], screens[2]

    if group == 'cli':
        for name in ('sample.cmd', 'keep.txt', 'out.txt', 'joined.txt'):
            run('mcopy', '-i', 'fat.img', '::'+name, 'result-'+name)
        files = run('mdir', '-b', '-i', 'fat.img', '::*').stdout.lower()
        assert b'gone.txt' not in files
        keep = (folder/'result-keep.txt').read_bytes().split(b'\x1a')[0]
        assert (folder/'result-out.txt').read_bytes().split(b'\x1a')[0] == keep
        assert (folder/'result-joined.txt').read_bytes().split(b'\x1a')[0] == keep * 2
        assert 'Duplicate field' in screens[3] and 'SHARED=ON' in screens[4]
        # PATH.EXE folds the value to uppercase; PATH.CMD preserves its input.
        expected = r'b:\alpha;b:\beta'
        if variant == 'original':
            expected = expected.upper()
        assert ('PATH=' + expected) in screens[18].splitlines()
        assert 'PATH=' in screens[20].splitlines()
    if group == 'dredix':
        # Console parity alone misses a change in the text stream's newline
        # translation. Check the saved file and the backup on the guest disk.
        original = (folder / 'keep.txt').read_bytes()
        for name, expected in [('keep.txt', b'xyz' + original), ('keep.bak', original)]:
            run('mcopy', '-i', 'fat.img', '::' + name, 'result-' + name)
            data = (folder / ('result-' + name)).read_bytes()
            assert data.startswith(expected), (name, data)
    if group in ('n-save', 'n-discard'):
        assert 'Save modifications on disk' in screens[-2] and screens[-1].endswith('B>')
        run('mcopy', '-i', 'fat.img', '::ccpm.sys', 'saved.sys')
        original = (ROOT / 'kernel/sysgen/ccpm.sys').read_bytes()
        saved = (folder / 'saved.sys').read_bytes()
        if group == 'n-discard':
            assert saved == original
        else:
            base = 128 + 16 * int.from_bytes(original[1:3], 'little')
            directory = base + int.from_bytes(original[base+0xc3e:base+0xc40], 'little')
            slots = [base + int.from_bytes(original[i:i+2], 'little')
                     for i in range(directory, directory + 42, 2)]
            assert len(saved) == len(original) and saved[:base] == original[:base]
            assert original[slots[2]] == 0 and saved[slots[2]] == 1
            assert saved[slots[1]] == 6 and saved[slots[14]:slots[14]+7] == b'English'
    if group in ('copymenu-file', 'editmenu-file'):
        assert screens[-1].endswith('B>'), screens[-1]
        filename = 'copied.dat' if group == 'copymenu-file' else 'menu.dat'
        run('mcopy', '-i', 'fat.img', '::' + filename, 'saved.dat')
        data = (folder / 'saved.dat').read_bytes()
        if group == 'editmenu-file':
            assert len(data) > (ROOT / 'base/menu.dat').stat().st_size
        assert data[:8] == b'MAIN    ' and len(data) > 1024
    if group == 'dredix-io':
        def content(name):
            run('mcopy', '-i', 'fat.img', '::' + name, 'result-' + name)
            return (folder/('result-' + name)).read_bytes().split(b'\x1a', 1)[0]
        assert 'Written OK' in screens[2], screens[2]
        assert content('lines.txt') == b'\r\n'.join([b'a'*253, b'b'*254, b'c'*254, b'c', b'last', b''])
        assert 'Cannot back up original' in screens[5], screens[5]
        assert content('busy.txt') == b'original\r\n'
        assert 'Memory to store text is full' in screens[7], screens[7]
        assert 'Incomplete load' in screens[9], screens[9]
        original = (folder/'huge.txt').read_bytes().split(b'\x1a')[0]
        assert content('huge.txt') == original
        assert 'Written OK' in screens[10], screens[10]
        partial = content('copy.txt')
        assert partial and len(partial) < len(original) and original.startswith(partial)
    return screens


def compare(work, group):
    if group == 'window-full':
        session(work, group, 'rebuilt')
        print('PASS: full floppy overwrite preserves the original snapshot', flush=True)
        return
    if group == 'copymenu-full':
        session(work, group, 'rebuilt')
        print('PASS: full disk write reported and destination directory preserved', flush=True)
        return
    if group == 'editmenu-new':
        session(work, group, 'rebuilt')
        print('PASS: new menu saved and reopened', flush=True)
        return
    if group.endswith('-short'):
        session(work, group, 'rebuilt')
        print(f'PASS: {group}, incomplete menu rejected and file preserved', flush=True)
        return
    if group in ('n-save', 'n-discard'):
        session(work, group, 'rebuilt')
        print(f'PASS: {group}, interactive national setup and kernel file verification', flush=True)
        return
    if group == 'dredix-io':
        session(work, group, 'rebuilt')
        print('PASS: dredix line boundaries, backup collision, partial load and save as', flush=True)
        return
    with ThreadPoolExecutor(2) as pool:
        old, new = pool.map(lambda v: session(work, group, v), ['original', 'rebuilt'])
    for index, (a,b) in enumerate(zip(old,new)):
        if group == 'batch' and index == 1:
            # The maintained USER message and trailing blank-line echoes differ.
            # Free-space counts depend on the size of BATCH itself.
            for screen in (a,b):
                assert 'User Number = 0' in screen and 'KEEP     TXT' in screen
                assert screen.count('Directory of Drive B') == 1 and screen.endswith('B>')
            assert 'Note:' in a and 'Note:' not in b
        elif group == 'cli' and index in (0, 4):
            # CHSET adds the TAIL field to its settings line, which wraps at column 80.
            echo, settings, prompt = a.splitlines()[0], a.splitlines()[1], a.splitlines()[-1]
            assert settings.endswith('MPMLOCK=OFF]'), a
            settings = settings[:-1] + ',TAIL=UPPER]'
            assert b == f'{echo}\n{settings[:80]}\n{settings[80:]}\n\n{prompt}', b
        elif group == 'cli' and index in (18, 20):
            # Each session checked its exact value. Compare echo, spacing and prompt.
            assert a.replace('\n\nPATH=', '\nPATH=').replace(r'B:\ALPHA;B:\BETA', r'b:\alpha;b:\beta') == b
        elif group == 'cli' and index in (23, 24):
            assert 'CONCURRENT PIP VERSION 4.1N' in b
            assert a == b.replace('CONCURRENT PIP VERSION 4.1N', 'CONCURRENT PIP VERSION 4.1')
        else:
            assert a == b, (group,index,a,b)
    if group in ('copymenu-file', 'editmenu-file'):
        assert (work / (group + '-original') / 'saved.dat').read_bytes() == (
            work / (group + '-rebuilt') / 'saved.dat').read_bytes()
    if group == 'cli':
        for name in ('sample.cmd','keep.txt','out.txt','joined.txt'):
            result = 'result-'+name
            assert (work/'cli-original'/result).read_bytes() == (work/'cli-rebuilt'/result).read_bytes()
    print(f'PASS: {group}, {len(old)} paired screens', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('groups', nargs='*')
    args = parser.parse_args()
    work = Path(tempfile.mkdtemp(prefix='cdos-release-'))
    try:
        for group in args.groups or CASES:
            compare(work, group)
    except BaseException:
        print('Diagnostics retained in', work, flush=True)
        raise
    shutil.rmtree(work)
