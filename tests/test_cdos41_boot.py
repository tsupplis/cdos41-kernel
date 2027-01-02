#!/usr/bin/env python3
"""Boot disposable 4.1 media and exercise shell, editor and console switching."""
from pathlib import Path
import argparse
import re
import shutil
import subprocess
import tempfile

from test_editor_cases import check_recall, check_editor

ROOT = Path(__file__).resolve().parent.parent
MEDIA = ROOT / 'media'


def screen(path):
    data = path.read_bytes()
    assert len(data) == 4000, 'Missing text video memory'
    return '\n'.join(''.join(chr(c) if 32 <= c < 127 else ' '
                             for c in data[at:at + 160:2])
                     for at in range(0, 4000, 160))


def check(video):
    emulator = shutil.which('pce-ibmpc')
    assert emulator, 'pce-ibmpc is required for the boot test'
    with tempfile.TemporaryDirectory(prefix='cdos-boot-') as td:
        folder = Path(td)
        (folder / "rom").symlink_to((MEDIA / "rom").resolve(), target_is_directory=True)
        shutil.copyfile(ROOT / 'tests/work/os.img', folder / 'cdos86.img')
        shutil.copyfile(ROOT / 'tests/work/bootdata.img', folder / 'cdostools.img')
        twist = ROOT / 'tools/pack_floppy_order.py'
        # Retain the launcher's CPU, ROMs and disk/controller configuration.
        # Only the host terminal/speaker drivers become null for this test.
        cfg = (MEDIA / 'cdos86.cfg').read_text()
        cfg = cfg.replace('driver = "sdl"', 'driver = "null"')
        cfg = cfg.replace('driver      = "sdl:lowpass=5000"', 'driver      = "null"')
        (folder / 'cdos86.cfg').write_text(cfg)
        commands = ['c f000000']
        snapshots = []
        editing = []
        switches = []
        symbols = dict((name, int(value, 16)) for value, name in
                       re.findall(r"\b([0-9A-F]{4})\s+([A-Z][A-Z0-9]*)",
                                  (ROOT / "kernel/con/squid.sym").read_text()))
        system = (ROOT / "kernel/sysgen/ccpm.sys").read_bytes()
        data_base = int.from_bytes(system[12:14], "little")
        top_address = f'{data_base:04x}:{symbols["TOPSCREEN"]:04x}'

        def save(name):
            snapshots.append((name, folder / (name + '.bin')))
            commands.append(f'save "{name}.bin" bin b800:0000 fa0')

        def type_command(text):
            keys = {' ': 'Space', '\n': 'Return', '\t': 'Tab', ';': 'Semicolon', '.': 'Period', '=': 'Equal', '[': 'LeftBracket', ']': 'RightBracket'}
            for char in text:
                if char == ':':
                    commands.extend(['key +Shift Semicolon -Shift', 'c 200000'])
                else:
                    commands.extend(['key ' + keys.get(char, char), 'c 200000'])
            commands.append('c 2000000')

        def key(chord):
            names = {'ctrl': 'Ctrl', 'alt': 'Alt', 'backspace': 'Backspace',
                     'left': 'Left', 'right': 'Right', 'up': 'Up', 'down': 'Down',
                     'home': 'Home', 'end': 'End', 'delete': 'Delete', 'tab': 'Tab'}
            parts = chord.split('-')
            modifiers = [names[p] for p in parts[:-1]]
            sequence = ['+' + p for p in modifiers]
            sequence.append(names.get(parts[-1], parts[-1]))
            sequence.extend('-' + p for p in reversed(modifiers))
            commands.extend(['key ' + ' '.join(sequence), 'c 200000'])

        def current(expected):
            name = 'editor-' + str(len(editing))
            save(name)
            editing.append((name, expected))

        def shortcut(chord, console):
            key(chord)
            commands.append('c 2000000')
            name = 'switch-' + str(len(switches)) + '.bin'
            commands.append(f'save "{name}" bin {top_address} 1')
            switches.append((name, console))

        save('boot')
        check_recall(type_command, key, current, shortcut)
        check_editor(type_command, key, current, shortcut)
        for console in range(4):
            shortcut('ctrl-alt-' + str(console + 1), console)
        for console in [0, 1, 2, 3, 0]:
            shortcut('ctrl-alt-tab', console)
        type_command('dir\n')
        save('dir')
        type_command('pip\n')
        save('pip')
        type_command('\n')
        save('return')
        type_command('pip b:bootchk.cmd=a:era.cmd\n')
        save('copy')
        type_command('dir b:\n')
        save('drive-b')
        type_command('user 1\n')
        save('user')
        type_command('user 0\n')
        type_command('cls\n')
        save('cls')
        type_command('b:sysdisk.cmd\n')
        save('sysdisk')
        type_command('b:sysdisk.cmd [off]\n')
        save('sysdisk-off')
        type_command('b:sysdisk.cmd [on]\n')
        save('sysdisk-on')
        # Ctrl-C at the prompt echoes ^C, discards the line and prompts again.
        type_command('cls\n;abc')
        key('ctrl-c')
        save('break')
        # From the first row of a two-row command the cursor first goes to
        # the end: the text stays whole and the next prompt is below it.
        wrapped = ';' + 'b' * 99
        type_command(wrapped)
        key('home')
        key('ctrl-c')
        commands.append('c 2000000')
        save('break-wrapped')
        # Ctrl-U and Ctrl-R leave the line the same way: '#' follows the whole
        # text and the new row starts below it. Ctrl-R keeps the cursor.
        type_command(wrapped)
        key('home')
        key('ctrl-u')
        type_command(';u\n')
        type_command(wrapped)
        key('home')
        key('ctrl-r')
        type_command('x')
        save('retype-wrapped')
        type_command('\n')
        # Ctrl-E continues below the whole text, from the first column.
        type_command(wrapped)
        key('home')
        key('ctrl-e')
        type_command('x')
        save('continue-wrapped')
        type_command('\n')
        # Sample the hardware cursor while a key repaints or crosses a line.
        # Each case gives the key and where it leaves the cursor, from the end.
        line = ';' + 'a' * 99
        watched = [('Home', 'Home', -100), ('insert', 'x', -99), ('Backspace', 'Backspace', -100),
                   ('End', 'End', 0), ('kill', '+Ctrl x -Ctrl', -100)]
        type_command(line)
        commands.append('s video')
        for _, chord, _ in watched:
            commands.append('key ' + chord)
            commands.extend(['c 3000', 's video'] * 200)
        type_command('\n')
        # A key rewrites only the cells from the first byte it changes, and
        # a move to the right replays only the cells it crosses. Mark the
        # cells of the line on the screen, press the key, and read back which
        # marks the editor replaced, and with what. Each case: keys pressed
        # first, cells marked, the key, marks kept from the left, text written.
        mark = 0xB1
        marked_text = ';abcdefgh'
        marking = [('append', [], 9, 'i', 9, 'i'),
                   ('Backspace at end', [], 10, 'backspace', 9, ' '),
                   ('Home', [], 9, 'home', 9, ''),
                   ('Right', [], 9, 'right', 0, ';'),
                   ('insert after the first byte', [], 9, 'x', 1, 'xabcdefgh'),
                   ('End', [], 10, 'end', 2, 'abcdefgh'),
                   ('Left', [], 10, 'left', 10, ''),
                   ('insert in the middle', ['left', 'left'], 10, 'y', 7, 'yfgh'),
                   ('Delete in the middle', [], 11, 'delete', 8, 'gh ')]
        type_command('cls\n' + marked_text)
        save('mark-line')
        for index, (_, before, marked, chord, _, _) in enumerate(marking):
            for moved in before:
                key(moved)
            # After cls the prompt is A> in the first row; the text follows it.
            commands.extend(f'e b800:{2 * cell:x} {mark:x}' for cell in range(2, 2 + marked))
            key(chord)
            save(f'mark-{index}')
        type_command('\n')
        # No Return between filling the field and the program's next read.
        for case in ('append', 'insert'):
            type_command('cls\nb:field\n')
            save(case + '-ready')
            if case == 'insert':
                type_command('abd')
                key('left')
                type_command('c')
            else:
                type_command('abcd')
            save(case + '-full')
            type_command('x')
            save(case + '-next')
        type_command('cls\nb:memerr\n')
        save('memerr')
        commands.append('q')
        with (folder / 'pce.log').open('wb') as log:
            result = subprocess.run([emulator, '-c', 'cdos86.cfg', '-t', 'null', '-g', video],
                                    cwd=folder, input=('\n'.join(commands) + '\n').encode(),
                                    stdout=log, stderr=subprocess.STDOUT, timeout=120)
        assert result.returncode == 0, (folder / 'pce.log').read_text(errors='replace')[-5000:]
        text = {name: screen(path) for name, path in snapshots}
        for name, expected in editing:
            lines = [line.rstrip() for line in text[name].splitlines()[:24] if line.strip()]
            actual = ''.join(lines)
            wanted = ('A>' + expected).expandtabs(8)
            assert (actual.endswith(wanted) or bool(expected) and lines[-1].lstrip() == expected.expandtabs(8)), (name, expected, text[name])
        for name, expected in switches:
            actual = (folder / name).read_bytes()
            assert actual == bytes([expected]), (name, expected, actual)
        rows = [row.rstrip() for row in text['break'].splitlines()[:24] if row.strip()]
        assert rows[-2:] == ['A>;abc^C', 'A>'], text['break']
        rows = [row.rstrip() for row in text['break-wrapped'].splitlines()[:24] if row.strip()]
        assert rows[-4:] == ['A>;abc^C', 'A>' + wrapped[:78], wrapped[78:] + '^C', 'A>'], text['break-wrapped']
        print('PASS: Ctrl-C cancels the prompt line', flush=True)
        rows = [row.rstrip() for row in text['retype-wrapped'].splitlines()[:24] if row.strip()]
        assert rows[-7:] == ['A>' + wrapped[:78], wrapped[78:] + '#', '  ;u',
                             'A>' + wrapped[:78], wrapped[78:] + '#',
                             '  x' + wrapped[:77], wrapped[77:]], text['retype-wrapped']
        rows = [row.rstrip() for row in text['continue-wrapped'].splitlines()[:24] if row.strip()]
        assert rows[-4:] == ['A>' + wrapped[:78], wrapped[78:],
                             ('x' + wrapped)[:80], ('x' + wrapped)[80:]], text['continue-wrapped']
        print('PASS: Ctrl-U, Ctrl-R and Ctrl-E leave a two-row line from its end', flush=True)
        # A repaint or a move of several cells happens with the cursor off.
        # It shows where the key found it and where the key leaves it. One
        # more cell allows for a sample between the two position registers.
        reports = [[int(value, 16) for value in crt.replace('-', ' ').split()] for crt in
                   re.findall(r'CRT=\[([0-9A-F -]+)\]', (folder / 'pce.log').read_text(errors='replace'))]
        assert len(reports) == 1 + 200 * len(watched), len(reports)
        cells = [None if crt[10] & 0x20 or (crt[14] << 8 | crt[15]) >= 2000 else crt[14] << 8 | crt[15]
                 for crt in reports]
        for index, (case, _, after) in enumerate(watched):
            seen = []
            for cell in cells[1 + 200 * index:201 + 200 * index]:
                if cell is not None and cell not in seen[-1:]:
                    seen.append(cell)
            assert seen[-1] == cells[0] + after and len(seen) <= 3, (case, seen, cells[0] + after)
        print('PASS: hidden repaint, Home, End and kill', flush=True)
        assert text['mark-line'].splitlines()[0].rstrip() == 'A>' + marked_text, text['mark-line']
        for index, (case, _, marked, _, kept, written) in enumerate(marking):
            wanted = (bytes([mark]) * kept + written.encode()).ljust(marked, bytes([mark]))
            shown = (folder / f'mark-{index}.bin').read_bytes()[4:4 + 2 * len(wanted):2]
            assert shown == wanted, (case, shown, wanted)
        print('PASS: each key rewrites only from its first changed byte', flush=True)
        prompt = lambda s: bool(re.search(r'^A>\s*$', s, re.M))
        assert 'Concurrent DOS 4.1' in text['boot'] and prompt(text['boot']), text['boot']
        assert 'PIP' in text['dir'].upper() and 'ERA' in text['dir'].upper() and prompt(text['dir']), text['dir']
        assert re.search(r'^\*\s*$', text['pip'], re.M), text['pip']
        assert prompt(text['return']), text['return']
        assert prompt(text['copy']) and 'error' not in text['copy'].lower(), text['copy']
        assert 'BOOTCHK' in text['drive-b'].upper() and prompt(text['drive-b']), text['drive-b']
        assert 'User Number = 1' in text['user'] and 'Note:' not in text['user'], text['user']
        assert prompt(text['cls']) and 'Concurrent' not in text['cls'], text['cls']
        assert "Can't Find Command" not in text['sysdisk'] and prompt(text['sysdisk']), text['sysdisk']
        assert 'The system drive is off' in text['sysdisk-off'], text['sysdisk-off']
        assert prompt(text['sysdisk-on']) and 'system drive is off' not in text['sysdisk-on'].split('b:sysdisk.cmd [on]')[-1], text['sysdisk-on']
        for case in ('append', 'insert'):
            for stage, expected in [('ready', 'FIELD READY'), ('full', 'FIELD ABCD'), ('next', 'NEXT X')]:
                snapshot = text[case + '-' + stage]
                assert expected in snapshot, (case, stage, snapshot)
            assert prompt(text[case + '-next']), text[case + '-next']
            print('PASS: Function 10 full field and next key', case, flush=True)
        assert 'MEMORY PASS' in text['memerr'] and prompt(text['memerr']), text['memerr']
        print('PASS: active process memory errors and caller allocation/free', flush=True)
        subprocess.run(['python3', str(ROOT / 'tools/pack_floppy_order.py'), 'untwist',
                        str(folder / 'cdostools.img'), str(folder / 'logical.img')], check=True)
        subprocess.run(['cpmcp', '-f', 'ccpm86-320', str(folder / 'logical.img'),
                        '0:bootchk.cmd', str(folder / 'bootchk.cmd')], cwd=MEDIA, check=True)
        content = (folder / 'bootchk.cmd').read_bytes()
        assert content == (ROOT / 'commands/era/era.cmd').read_bytes(), 'PIP changed the copied command'
        print(f'PASS: PCE {video}: 4.1 prompt, DIR, native PIP, cross-drive copy, line editing/recall, console shortcuts, CLS, USER and SYSDISK')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--video', default='vga', choices=['vga', 'cga'])
    check(parser.parse_args().video)
