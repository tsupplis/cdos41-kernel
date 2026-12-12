; BDOS function 12 identifies the system in AH and the version in AL.
code segment word public 'code'
        assume cs:code
        public OSVERS_
OSVERS_:
        push es
        mov cx,12
        int 0e0h
        pop es
        ret
code ends
        end
