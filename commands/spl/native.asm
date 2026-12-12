; Return the full BDOS AX, including extended filesystem status in AH.
code segment word public 'code'
        assume cs:code
        public XDOS_
XDOS_:
        push bp
        mov bp,sp
        push si
        push di
        push es
        mov cx,[bp+4]
        mov dx,[bp+6]
        int 0e0h
        pop es
        pop di
        pop si
        pop bp
        ret

; S_SYSDAT returns ES:BX. Byte 75 is the zero-based system drive.
        public G_SYSDSK_
G_SYSDSK_:
        push es
        mov cx,154
        int 0e0h
        xor ax,ax
        mov al,es:[bx+75]
        pop es
        ret
code ends
        end
