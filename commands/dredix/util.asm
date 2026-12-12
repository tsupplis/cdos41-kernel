code segment word public 'code'
        assume cs:code


	PUBLIC  RAWIO_
	PUBLIC	MOVEDATA_
;
;	EQUATES
;
bdos		equ	0E0H		; bdos interrupt
s_sysdat	equ	9AH		; to get system data seg
p_pdadr		equ	9CH		; to get proc desc addr
uda		equ	10H		; offset into proc desc
;
;
;	int RAWIO_()
;			C_RAWIO, 2nd arg = 0FDH
RAWIO_:
						; c entry protocol
	push	bp
	mov	bp,sp
	push	si
	push	di
	push	ds				; save ds
	push	es				; save es

	mov	cl,6
	mov	dl,0fdh
	int	bdos

	pop	es				; restore es
	pop	ds				; restore ds
						; c exit protocol
	lea	si,[bp-4]
	pop	di
	pop	si
	pop	bp
	ret


; MOVEDATA_(sseg, soff, dseg, doff, nbytes);
;
MOVEDATA_:
						;  [bp] = return addr
						; [bp+2] = old bp
						; [bp+4] = sseg
						; [bp+6] = soff
						; [bp+8] = dseg
						; [bp+10] = doff
						; [bp+12] = nbytes
	push	bp
	mov	bp,sp
	push	si
	push	di
	push	es
	push	ds
;
	mov	es,[bp+8]
	mov	ds,[bp+4]
	mov	si,[bp+6]
	mov	di,[bp+10]
	mov	cx,[bp+12]

	rep	movsb
	
;
	pop	ds
	pop	es				; c exit protocol
	lea	sp,[bp-4]
	pop	di
	pop	si
	pop	bp
	ret

code ends
        end
