;*****************************************************************************
; CHKDOSFS native adapter. Aztec C near-call ABI, 16-bit parameters.
; Uses the same SYSDAT/DPB/XIOS interface as DOS Plus CHKDSK's CDOS branch.
; C enforces write permission and owns the MXdisk lifecycle; these routines
; preserve SI, DI, BP, DS and ES, and return status/pointers through AX.
;*****************************************************************************
        public OSCALL_,KINIT_,KGETDP_,KOPEN_,KKEEP_,KERROR_,KREAD_,KWRITE_
; Aztec identifies the data group by the dataseg name. DS-relative disk
; state and the DMA buffer must be allocated separately from code.
dataseg segment word public 'data'
sysseg  dw 0
udaseg  dw 0
pdaddr  dw 0
io_func dw 0
oldkeep dw 0
olderr  db 0
        db 0
bounce  db 1056 dup (?)
dataseg ends
codeseg segment para public 'code'
        assume cs:codeseg,ds:dataseg

; Full-word BDOS result; preserve segment and C frame registers.
OSCALL_:
        push bp
        mov bp,sp
        push si
        push di
        push ds
        push es
        mov cx,[bp+4]
        mov dx,[bp+6]
        int 0e0h
        pop es
        pop ds
        pop di
        pop si
        pop bp
        ret

; Capture SYSDAT, current process descriptor and its UDA segment.
KINIT_:
        push bp
        push si
        push di
        push ds
        push es
        mov cx,154
        int 0e0h
        mov sysseg,es
        mov cx,156
        int 0e0h
        mov pdaddr,bx
        mov ax,es:[bx+10h]
        mov udaseg,ax
        pop es
        pop ds
        pop di
        pop si
        pop bp
        ret

; KGETDP_(drive, destination): copy all 29 bytes of the physical DPB.
KGETDP_:
        push bp
        mov bp,sp
        push si
        push di
        push ds
        push es
        mov bx,[bp+4]
        shl bx,1
        mov es,sysseg
        mov bx,es:[bx+0c18h]
        xor ax,ax
        or bx,bx
        jz dpb_done
        mov si,es:[bx+8]
        or si,si
        jz dpb_done
        mov di,[bp+6]
        push ds
        push es
        pop ds
        pop es
        mov cx,29
        cld
        rep movsb
        mov ax,1
 dpb_done:
        pop es
        pop ds
        pop di
        pop si
        pop bp
        ret

; Open-drive vector, checked again after acquiring MXdisk.
KOPEN_:
        push es
        mov es,sysseg
        mov ax,word ptr es:[88h]
        pop es
        ret

; KKEEP_(1) saves/sets P_KEEP. KKEEP_(0) restores the saved bit only.
KKEEP_:
        push bp
        mov bp,sp
        push es
        mov es,sysseg
        mov bx,pdaddr
        cmp word ptr [bp+4],0
        jz keep_restore
        mov ax,es:[bx+6]
        and ax,2
        mov oldkeep,ax
        or word ptr es:[bx+6],2
        jmp short keep_done
keep_restore:
        and word ptr es:[bx+6],0fffdh
        mov ax,oldkeep
        or es:[bx+6],ax
keep_done:
        pop es
        pop bp
        ret

; Return disk errors to the caller rather than offering Ignore; restore exactly.
KERROR_:
        push bp
        mov bp,sp
        push es
        mov es,udaseg
        cmp word ptr [bp+4],0
        jz error_restore
        mov al,byte ptr es:[10h]
        mov olderr,al
        mov byte ptr es:[10h],0feh
        jmp short error_done
error_restore:
        mov al,olderr
        mov byte ptr es:[10h],al
error_done:
        pop es
        pop bp
        ret

; KREAD_/KWRITE_(drive, track, sector, buffer): XIOS10/11, one sector.
; A 512-byte-aligned bounce buffer cannot cross a 64 KiB DMA page. Copy it
; to the C buffer only after a successful read, never after an I/O error.
KREAD_:
        mov ax,10
        jmp short sector_io
KWRITE_:
        mov ax,11
sector_io:
        mov io_func,ax
        push bp
        mov bp,sp
        push si
        push di
        push ds
        push es
        mov ax,offset bounce
        add ax,15
        mov cl,4
        shr ax,cl
        mov dx,ds
        add ax,dx
        add ax,31
        and ax,0ffe0h
        push bp
        push ax
        cmp io_func,11
        jne prepare_iopb
        push es
        mov es,ax
        mov si,[bp+10]
        xor di,di
        mov cx,256
        cld
        rep movsw
        pop es
prepare_iopb:
        mov cx,[bp+4]
        mov ch,1
        push cx
        push word ptr [bp+6]
        push word ptr [bp+8]
        push ax
        xor ax,ax
        push ax
        mov es,udaseg
        mov ax,io_func
        mov ds,sysseg
        call dword ptr [28h]
        add sp,10
        pop dx
        pop bp
        pop es
        pop ds
        push ds
        push es
        or ax,ax
        jnz read_done
        cmp io_func,10
        jne read_done
        mov cx,ds
        mov es,cx
        mov ds,dx
        xor si,si
        mov di,[bp+10]
        mov cx,256
        cld
        rep movsw
read_done:
        pop es
        pop ds
        pop di
        pop si
        pop bp
        ret
codeseg ends
        end
