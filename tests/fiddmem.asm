; Verify that CONFIDD returned enough memory to load a transient program.
; This fixture has no dependency on a command from the distribution.
bits 16
cpu 8086
org 100h
    mov dx, message
    mov ah, 9
    int 21h
    mov ax, 4c00h
    int 21h
message db 'FIDD transient loaded', 13, 10, '$'
