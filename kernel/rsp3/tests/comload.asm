; Check the image before using the initial stack or issuing a DOS call.
bits 16
cpu 8086
org 100h
    mov dx,failed
    mov ax,sp
    mov cl,4
    shr ax,cl
    mov bx,ss
    add ax,bx
    cmp ax,[2]                   ; PSP end segment is exclusive
    jae report
    mov di,100h+(RECORDS-1)*128
    mov cx,128
    mov al,0a5h
    cld
    repe scasb
    jne report
    mov dx,passed
report:
    mov ah,9
    int 21h
    int 20h
failed db 'COM LOAD FAIL',13,10,'$'
passed db 'COM LOAD PASS',13,10,'$'
    times RECORDS*128-($-$$) db 0a5h
