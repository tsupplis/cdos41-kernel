#!/usr/bin/env python3
"""Exercise the built SETENV.CMD and the DOS PATH consumer on disposable media."""
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[3]
MEDIA = ROOT / 'media'
KEYS = {' ': 'Space', ':': '+Shift Semicolon -Shift', '.': 'Period',
        '=': 'Equal', '\\': 'Backslash', '[': 'LeftBracket', ']': 'RightBracket',
        '/': 'Slash', '?': '+Shift Slash -Shift'}

# Every snapshot must return to the shell. Check each answer independently of
# output still visible from earlier commands, especially after replacement/delete.
CASES = [
    ('help', 'setenv [help]', ['SETENV [NAME[=value]]  (empty value removes NAME)']),
    ('oldhelp', 'setenv /?', ['Environment variable not found.']),
    ('add', 'setenv TeMp=Mixed Case', []),
    ('query', 'setenv temp', ['TEMP=Mixed Case']),
    ('replace', 'setenv tEmp=New  Value=x', []),
    ('replaced', 'setenv TEMP', ['TEMP=New  Value=x']),
    ('badname', 'setenv BAD NAME=value', ['Invalid environment variable name.']),
    ('noname', 'setenv =value', ['Missing environment variable name.']),
    ('pathset', r'setenv path=B:\TOOLS', []),
    ('dospath', 'b:path', [r'PATH=B:\TOOLS']),
    ('list', 'setenv', None),
    ('longone', 'setenv longone=' + 'x'*100, []),
    ('longtwo', 'setenv longtwo=' + 'y'*100, []),
    ('capacity', 'setenv longtwo', ['LONGTWO=' + 'y'*100]),
    ('delete', 'setenv tEmP=', []),
    ('missing', 'setenv temp', ['Environment variable not found.']),
]


def prepare(folder):
    def run(*args):
        subprocess.run(args, cwd=folder, stdout=subprocess.DEVNULL, check=True)

    shutil.copyfile(MEDIA/'diskdefs', folder/'diskdefs')
    twist = str(ROOT/'tools/pack_floppy_order.py')
    run('python3', twist, 'untwist', MEDIA/'cdos86base.img', 'a.logical')
    run('cpmcp', '-f', 'ccpm86-320', 'a.logical', ROOT/'kernel/sysgen/ccpm.sys',
        ROOT/'commands/setenv/setenv.cmd', '0:')
    run('python3', twist, 'twist', 'a.logical', 'cdos86.img')
    run('mformat', '-C', '-i', 'fat.img', '-t', '40', '-h', '2', '-n', '8', '-c', '2', '::')
    run('mmd', '-i', 'fat.img', '::FIRST')
    run('mcopy', '-i', 'fat.img', ROOT/'base/path.exe', '::PATH.EXE')
    run('mmd', '-i', 'fat.img', '::SECOND')
    cfg = (MEDIA/'cdos86.cfg').read_text()
    cfg = cfg.replace('driver = "sdl"', 'driver = "null"').replace('sdl:lowpass=5000', 'null')
    cfg = cfg.replace('cdostools.img', 'fat.img')
    cfg = re.sub(r'(?m)^path\s*=\s*"([^"\n]+)"',
                 lambda m: f'path = "{MEDIA / m[1]}"', cfg)
    (folder/'cdos86.cfg').write_text(cfg)


def exercise(folder):
    commands = ['c f000000']
    for label, command, _ in CASES:
        for ch in command:
            key = KEYS.get(ch, f'+Shift {ch.lower()} -Shift' if ch.isupper() else ch)
            commands.extend(['key ' + key, 'c 200000'])
        commands.extend(['key Return', 'c 1000000', f'save "{label}.bin" bin b800:0000 fa0'])
    with (folder/'log').open('wb') as log:
        subprocess.run(['pce-ibmpc', '-c', 'cdos86.cfg', '-t', 'null', '-g', 'vga'],
                       cwd=folder, input=('\n'.join(commands + ['q'])+'\n').encode(),
                       stdout=log, stderr=log, timeout=240, check=True)

    for label, command, expected in CASES:
        frame = (folder/(label+'.bin')).read_bytes()
        rows = [frame[i:i+160:2].decode('cp437').rstrip() for i in range(0, 3840, 160)]
        screen = '\n'.join(rows).rstrip()
        assert screen.endswith('A>'), (label, screen)
        # Rejoin physical display rows for commands and values wider than 80.
        text = ''.join(rows).removesuffix('A>')
        before, echo, answer = text.rpartition('A>' + command)
        assert echo, (label, screen)
        if expected is None:
            assert 'TEMP=New  Value=x' in answer and r'PATH=B:\TOOLS' in answer, screen
        else:
            assert answer == ''.join(expected), (label, answer, screen)
    print(f'PASS: {len(CASES)} native SETENV cases, including DOS PATH interoperability')


if __name__ == '__main__':
    folder = Path(tempfile.mkdtemp(prefix='cdos-setenv-'))
    try:
        prepare(folder)
        exercise(folder)
    except BaseException:
        print('Diagnostics retained in', folder, flush=True)
        raise
    shutil.rmtree(folder)
