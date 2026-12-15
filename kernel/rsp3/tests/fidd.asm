; Disposable CONFIDD initialization test. No drives or hardware are installed.
bits 16
cpu 8086
org 0

 dd -1
 dw 0, strategy, initialize
 times 8 db 0

strategy:
 retf

; CONFIDD passes the initialization request at ES:BX with DS = driver.
; Check a distinct word in every record, including across segment boundaries.
initialize:
 push ds
 mov ax,ds
 mov cx,1
.check:
 mov ds,ax
 cmp [126],cx
 jne .bad
 add ax,8
 inc cx
 cmp cx,RECORDS
 jbe .check
 pop ds
 mov byte [es:bx+13],0
 mov word [es:bx+14],128
 mov [es:bx+16],ds
 mov word [es:bx+3],0100h
 push es
 push bx
 mov dx,message
 mov ah,9
 int 21h
 pop bx
 pop es
 retf
.bad:
 pop ds
 mov word [es:bx+3],8100h
 retf

%defstr count RECORDS
message db 'FIDD OK ',count,13,10,'$'
%assign n 1
%rep RECORDS
 times n*128-2-($-$$) db 0
 dw n
 %assign n n+1
%endrep
