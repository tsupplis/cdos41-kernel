#!/usr/bin/env python3
"""Boot the optional CDOS driver loader on disposable PCE media."""
from pathlib import Path
import shutil
import subprocess
import tempfile
import time

from test_cdos41_boot import MEDIA, ROOT, screen


def prepare(folder, records):
    def run(*args):
        subprocess.run(args, cwd=MEDIA, check=True, capture_output=True)

    image = folder / 'logical.img'
    boot = ROOT / 'commands/dskmaint'
    run('python3', ROOT/'tools/pack_floppy_320.py', image, '--format', 'ccpm86-320',
        '--boot', boot/'bootsect.bin', '--loader', boot/'loader.bin')

    def add(source, name):
        run('cpmcp', '-f', 'ccpm86-320', image, source, '0:' + name)

    add(ROOT/'kernel/sysgen/ccpmfidd.sys', 'CCPM.SYS')
    add(ROOT/'commands/show/show.cmd', 'SHOW.CMD')
    add(ROOT/'commands/ver/ver.cmd', 'VER.CMD')
    config = folder / 'config.sys'
    config.write_bytes(b'DEVICE=TEST.SYS\r\n\x1a')
    add(config, 'CONFIG.SYS')
    if records is not None:
        driver = folder / 'test.sys'
        run('nasm', '-f', 'bin', f'-DRECORDS={records}', ROOT/'kernel/rsp3/tests/fidd.asm',
            '-o', driver)
        assert driver.stat().st_size == records * 128
        add(driver, 'TEST.SYS')
    run('python3', ROOT/'tools/pack_floppy_order.py', 'twist', image, folder/'cdos86.img')
    shutil.copyfile(MEDIA/'cdostools.img', folder/'cdostools.img')
    (folder/'rom').symlink_to(MEDIA/'rom', target_is_directory=True)
    cfg = (MEDIA/'cdos86.cfg').read_text().replace('driver = "sdl"', 'driver = "null"')
    cfg = cfg.replace('driver      = "sdl:lowpass=5000"', 'driver      = "null"')
    (folder/'cdos86.cfg').write_text(cfg)


def prompt(pce, folder, command=''):
    """Wait for a complete command echo and a fresh shell prompt."""
    snapshot = folder / 'screen.bin'
    if command:
        for key in [*command, 'Return']:
            pce.stdin.write(f'key {key}\nc 28000\n')
    deadline = time.monotonic() + 15
    text = ''
    while time.monotonic() < deadline:
        snapshot.unlink(missing_ok=True)
        pce.stdin.write('c 60000\nsave "screen.bin" bin b800:0000 fa0\n')
        pce.stdin.flush()
        while not snapshot.exists() or snapshot.stat().st_size != 4000:
            if pce.poll() is not None or time.monotonic() >= deadline:
                raise AssertionError(('PCE stopped responding', command, text))
            time.sleep(.003)
        text = '\n'.join(line.rstrip() for line in screen(snapshot).splitlines()[:24]).rstrip()
        if text.endswith('\nA>'):
            if not command:
                return text
            echo = 'A>' + command + '\n'
            if echo in text:
                return text.rsplit(echo, 1)[1]
    raise AssertionError(('Missing CDOS prompt', command, text))


def check(records):
    with tempfile.TemporaryDirectory(prefix='cdos-fidd-') as td:
        folder = Path(td)
        prepare(folder, records)
        with subprocess.Popen(['pce-ibmpc', '-c', 'cdos86.cfg', '-t', 'null', '-g', 'vga'],
                              cwd=folder, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL,
                              stderr=subprocess.STDOUT, text=True) as pce:
            try:
                boot = prompt(pce, folder)
                if records is None:
                    assert 'Error: Opening FIDD File' in boot, boot
                else:
                    assert f'FIDD OK {records}' in boot.splitlines() and 'Error:' not in boot, boot
                # Built-ins still work if CONFIDD has retained the largest free block.
                show = prompt(pce, folder, 'show')
                assert 'A: RW, Space:' in show, show
                ver = prompt(pce, folder, 'ver')
                assert 'Mode (PC-MODE)' in ver, ver
                pce.stdin.write('q\n')
                pce.stdin.flush()
                assert pce.wait(timeout=5) == 0
            finally:
                if pce.poll() is None:
                    pce.kill()
    label = 'missing driver' if records is None else f'{records} records'
    print(f'PASS: CONFIDD {label}, SHOW and VER', flush=True)


if __name__ == '__main__':
    for size in (None, 127, 128, 129, 513):
        check(size)
