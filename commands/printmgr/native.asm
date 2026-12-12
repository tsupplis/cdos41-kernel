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
code ends
        end
