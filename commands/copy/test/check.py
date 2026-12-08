#!/usr/bin/env python3
"""Isolated command-tail regression cases."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parents[1] / 'tools'))
from test_pctmp_recovery import near
from test_fat_recovery import hook

def check():
    image = (ROOT / 'copy.exe').read_bytes()
    cases = ['', 'A.TXT B.TXT', 'A.TXT+B.TXT C.TXT',
             'A.TXT+B.TXT+C.TXT D.TXT', 'N:A.TXT O:B.TXT /V',
             'C:\\A.TXT B.TXT', 'A.TXT D:\\B.TXT',
             '\\DIR\\A.TXT B.TXT', 'A.TXT+B:\\C.TXT D.TXT']
    count = 0
    for text in cases:
        code = bytearray(image[512:])
        # Stop after tail preparation. Stub only output and direct exit;
        # reject any accidental route through file-deleting cleanup.
        code[0xab] = 0xc3
        hook(code, 0x803, 'mov byte [es:0f000h],1\nret')
        hook(code, 0x363, 'mov byte [es:0f001h],1\nret')
        hook(code, 0x342, 'mov byte [es:0f002h],1\nret')
        raw = (text + '\r').encode().ljust(128, b'\0')
        rejected = '\\' in text
        body = '''add ax,1000h
 mov es,ax
 mov bx,ax
 add ax,1000h
 mov ds,ax
 mov si,0f100h
 mov di,0f100h
 mov cx,128
 mov dl,'+'
 mov al,' '
 mov word [es:0f000h],0
 mov byte [es:0f002h],0
 mov byte [es:266h],0
'''
        body += '\n'.join(f'mov byte [0f100h+{i}],{v}' for i,v in enumerate(raw))
        body += f'''\ncall far [cs:target]
 cmp byte [es:0f000h],{int(rejected)}
 jne failed
 cmp byte [es:0f001h],{int(rejected)}
 jne failed
 cmp byte [es:0f002h],0
 jne failed
'''
        if not rejected:
            output = raw.replace(b'+', b' +')
            body += f'cmp byte [es:266h],{255 if "+" in text else 0}\njne failed\n'
            for i,v in enumerate(output):
                body += f'cmp byte [es:0f100h+{i}],{v}\njne failed\n'
        near(code, 0x9d, body)
        count += 1
    print(f'PASS: {count} command-tail cases: filenames, concatenation, floating drives, /V, path rejection and no deletion cleanup (I/O stubbed)')


if __name__ == '__main__':
    check()
