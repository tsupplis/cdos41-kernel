; Native PCTMP environment access for Aztec's near-call, small-model ABI.
; BDOS P_PDADR returns ES:BX. Parent descriptors share the system segment.
p_pdadr         equ 156
pd_name         equ 08h
pd_uda          equ 10h
pd_parent       equ 1eh
uda_codeseg     equ 50h
ms_environment  equ 0ah

dataseg segment word public 'data'
owner_name      db 'PCTmp'
ms_entry        dw 3, 0         ; Far entry at offset 3 in the owner's code
env_segment     dw 0
env_capacity    dw 0
dataseg ends

codeseg segment para public 'code'
        assume cs:codeseg,ds:dataseg
        public rawtail_,envread_,envwrite_

; Croot runs before argument parsing or disk I/O. The original base page
; occupies the first 256 bytes of the CMD data group. Return its counted tail.
rawtail_:
        mov ax,80h
        ret

; int envread(char *destination, int capacity)
; Bind only after the parent supplies a usable segment and a bounded size.
envread_:
        push bp
        mov bp,sp
        push si
        push di
        push ds
        push es
        mov word ptr env_capacity,0
        mov cx,p_pdadr
        int 0e0h
        mov dx,64                ; Bound malformed or cyclic parent chains
        cld
find_owner:
        or bx,bx
        jz unsupported
        mov di,bx
        add di,pd_name
        mov si,offset owner_name
        mov cx,5
        repe cmpsb
        je owner_found
        mov bx,es:[bx+pd_parent]
        dec dx
        jnz find_owner
        jmp short unsupported

owner_found:
        mov es,es:[bx+pd_uda]
        mov ax,es:[uda_codeseg]
        mov word ptr ms_entry+2,ax
        mov cx,ms_environment
        call dword ptr ms_entry
        cmp ax,0ffffh
        je unsupported
        or ax,ax
        jz unsupported
        cmp dx,2
        jb unsupported
        cmp dx,[bp+6]
        ja unsupported

        mov env_segment,ax
        mov env_capacity,dx
        mov di,[bp+4]
        mov cx,dx
        push ds
        pop es                   ; ES:DI = caller's near buffer
        mov ds,ax                ; DS:SI = shared environment
        xor si,si
        cld
        rep movsb
        mov ax,dx
        jmp short read_done
unsupported:
        xor ax,ax
read_done:
        pop es
        pop ds
        pop di
        pop si
        pop bp
        ret

; void envwrite(const char *source)
; Commit the entire validated replacement using the last successful read.
envwrite_:
        push bp
        mov bp,sp
        push si
        push di
        push es
        mov cx,env_capacity
        jcxz write_done
        mov es,env_segment
        xor di,di
        mov si,[bp+4]
        cld
        rep movsb
write_done:
        pop es
        pop di
        pop si
        pop bp
        ret
codeseg ends
        end
