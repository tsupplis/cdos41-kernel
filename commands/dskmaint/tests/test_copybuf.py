"""Run the linked COPY buffer arithmetic on synthetic CP/M and DOS DPBs."""
from pathlib import Path
import re
import subprocess
import tempfile
import sys

rasm, link, emu = sys.argv[1:]

image = bytearray(Path('dskmaint.cmd').read_bytes())
module = Path('dskmaint.map').read_text(errors='replace').split(
    'map for module:  SQUIDDM2A')[1].split('map for module:')[0]
code, data = [int(x, 16) for x in re.findall(r'\(0000:([0-9A-F]+)-', module)]
sym = {name: int(value, 16) for value, name in re.findall(
    r'\b([0-9A-F]{4})\s+([A-Z_0-9]+)', Path('squiddm2.sym').read_text(errors='replace'))}

def check(work, size, sectors, capacity, dos):
    # The loader stores the inclusive last byte of EXTRA as a 24-bit offset.
    last = size - 1
    dpb = data + sym['SOURCE_DPB']
    start = dpb + (12 if dos else 0)
    source = f"""
        cseg
        mov word ptr .12,{last & 65535}
        mov byte ptr .14,{last >> 16}
        mov word ptr .15,1000h
        mov word ptr .{dpb},0ffffh
        mov word ptr .{start},{sectors}
        mov byte ptr .{start+3},15
        mov word ptr .{start+5},157
        mov word ptr .{start+13},1
        mov byte ptr .{start+15},2
        mov ax,{code+sym['SIZE_DISK']}
        call ax
"""
    if capacity:
        source += f"""
        jc fail
        mov ax,{code+sym['START_PARAMS']}
        call ax
        mov word ptr .{data+sym['BUF_INDEX']},0
        mov si,{capacity}
        mov di,1000h
again:
        cmp word ptr .{data+sym['DMA_SEG']},di
        jne fail
        mov ax,{code+sym['ADJUST_PARAMS']}
        call ax
        dec si
        jz full
        or al,al
        jnz fail
        add di,{sectors*32}
        jmps again
full:
        cmp al,1
        jne fail
        cmp word ptr .{data+sym['DMA_SEG']},di
        jne fail
"""
    else:
        source += '        jnc fail\n'
    source += """
        mov cl,2
        mov dl,'Y'
        int 224
fail:   xor cx,cx
        int 224
        end
"""
    (work / 'probe.a86').write_bytes(source.replace('\n','\r\n').encode())
    result = subprocess.run([rasm, 'probe.a86'], cwd=work, check=True, capture_output=True, timeout=10)
    assert re.search(rb'Number of errors:\s+0\.', result.stdout), result.stdout
    subprocess.run([link, 'probe=probe'], cwd=work, check=True, capture_output=True, timeout=10)
    probe = (work / 'probe.cmd').read_bytes()
    driver = probe[128:128+int.from_bytes(probe[1:3],'little') * 16]
    assert 0 < len(driver) < code
    # Replace only the entry code in a disposable copy. The linked
    # SIZE_DISK, START_PARAMS and ADJUST_PARAMS run without disk I/O.
    test = image.copy()
    test[128:128+len(driver)] = driver
    (work / 'test.cmd').write_bytes(test)
    result = subprocess.run([emu, 'test.cmd'], cwd=work, check=True, capture_output=True, timeout=5)
    assert result.stdout.strip() == b'Y', (
        'dskmaint.cmd: incorrect track limit', size, sectors, capacity, dos, result.stdout, result.stderr)

# EXTRA bytes, 512-byte sectors per track, expected whole tracks.
cases = [(8192, 18, 0), (9216, 18, 1), (18432, 18, 2), (24576, 18, 2),
         (24576, 8, 6), (65536, 8, 16), (73728, 9, 16), (30720, 15, 4),
         (24576, 0, 0), (24576, 128, 0)]
with tempfile.TemporaryDirectory() as folder:
    for size, sectors, capacity in cases:
        for dos in (False, True):
            check(Path(folder), size, sectors, capacity, dos)
print('PASS: 20 COPY track limits and DMA boundaries on native and DOS DPBs')
