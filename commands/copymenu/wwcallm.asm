;/*	WWCALL.A86	8/12/83 - 10/17/83	LEE JAY LORENZEN	*/
;* last mod 9 MAR 85...JMB...see ";*"

code segment word public 'code'
        assume cs:code

	PUBLIC	WM_PK_
	PUBLIC	WM_CALL_
	PUBLIC	IO_CALL_
	PUBLIC	WM_MXQ_X_	;*
;
;	EQUATES
;
bdos		equ	0E0H		; bdos interrupt
s_sysdat	equ	9AH		; to get system data seg
p_pdadr		equ	9CH		; to get proc desc addr
uda		equ	10H		; offset into proc desc
;
;
;		VOID
;	IO_CALL(pax,pbx,pcx,pdx);
;		WORD		*pax,
;				*pbx,
;				*pcx,
;				*pdx;
;
;
IO_CALL_:
						; c entry protocol
	push	bp
	mov	bp,sp
	push	si
	push	di
						; 4[bp] = offset of pax;
						; 6[bp] = offset of pbx;
						; 8[bp] = offset of pcx;
						; 10[bp] = offset of pdx;
	push	ds				; save ds
	push	es				; save es

	call	xios_setup			; set up xios entry point
						; set up ax,bx,cx,dx for call
	mov	bx,[bp+4]
	mov	ax,[bx]				; ax = *pax
	mov	bx,[bp+8]
	mov	cx,[bx]				; cx = *pcx
	mov	bx,[bp+10]
	mov	dx,[bx]				; dx = *pdx
	mov	bx,[bp+6]
	mov	bx,[bx]				; bx = *pbx

	call	xios_call			; XIOS back door entry point
						; return ax,bx,cx,dx
	push	bx
	mov	bx,[bp+4]
	mov	[bx],ax				; *pax = ax
	pop	ax
	mov	bx,[bp+6]
	mov	[bx],ax				; *pbx = bx
	mov	bx,[bp+8]
	mov	[bx],cx				; *pcx = cx
	mov	bx,[bp+10]
	mov	[bx],dx				; *pdx = dx

	pop	es				; restore es
	pop	ds				; restore ds
						; c exit protocol
	lea	si,[bp-4]
	pop	di
	pop	si
	pop	bp
	ret
;
;		VOID
;	WM_CALL(pimhere,pnvc,ptop);
;		WORD		*pimhere,
;				*pnvc,
;				*ptop;
;
;
WM_CALL_:
						; c entry protocol
	push	bp
	mov	bp,sp
	push	si
	push	di
						; 4[bp] = offset of pimhere;
						; 6[bp] = offset of pnvc;
						; 8[bp] = offset of ptop;
	push	ds				; save ds
	push	es				; save es

	call	xios_setup			; set up xios entry point

	mov	al,16				; get pointer to window data
	mov	dl,0ffh				;   block

	call	xios_call			; XIOS back door entry point

	mov	si,ax
	mov	ah,0
	mov	al,es:[si]
	mov	bx,[bp+4]
	mov	[bx],ax				; *pimhere = im_here
	inc	si
	mov	bx,[bp+6]
	mov	al,es:[si]
	mov	[bx],ax				; *pnvc = nvc
	add	si,ax
	mov	bx,[bp+8]
	mov	al,es:[si]
	mov	[bx],ax				; *ptop = [priority+nvc]

	pop	es				; restore es
	pop	ds				; restore ds
						; c exit protocol
	lea	si,[bp-4]
	pop	di
	pop	si
	pop	bp
	ret
;
;
;
;		VOID
;	WM_PK(cmd,vc,index,pvalue);
;		WORD		cmd,		/* 0 -> peek, 1 -> poke	*/
;				vc,
;				index,
;				*pvalue;
;
;
WM_PK_:
						; c entry protocol
	push	bp
	mov	bp,sp
	push	si
	push	di
						; 4[bp] = offset of cmd;
						; 6[bp] = offset of vc;
						; 8[bp] = offset of index
						; 10[bp] = offset of pvalue;
	push	ds				; save ds
	push	es				; save es

	call	xios_setup			; set up xios entry point

	mov	al,16				; get pointer to vc structure
	mov	dx,[bp+6]			; dx = vc number

	call	xios_call			; XIOS back door entry point

	mov	si,ax				; ax -> vc structure
	mov	ax,[bp+8]
	add	si,ax				; es:si -> word to peek or poke
	mov	bx,[bp+10]			; bx = offset of pvalue

	mov	ax,[bp+4]
	cmp	ax,0
	jnz	wm_poke
wm_peek:
	mov	ax,es:[si]
	mov	[bx],ax				; do peek
	jmp	wm_pkdone
wm_poke:
	mov	ax,[bx]
	mov	es:[si],ax			; do poke
wm_pkdone:
	pop	es				; restore es
	pop	ds				; restore ds
						; c exit protocol
	lea	si,[bp-4]
	pop	di
	pop	si
	pop	bp
	ret
;
;
;		VOID
;	WM_MXQ(getorfree, vc);
;		WORD		getorfree,
;				vc;
;
;
WM_MXQ_X_:					;* for io-redir.
						; c entry protocol
	push	bp
	mov	bp,sp
	push	si
	push	di
						; 4[bp] = getorfree;
						; 6[bp] = vc;
	push	ds				; save ds
	push	es				; save es

	call	xios_setup			; set up xios entry point
						; set up ax,bx,cx,dx for call
	mov	dx,[bp+6]			; dx = vc number
	mov	ax,16

	call	xios_call			; XIOS back door entry point

	mov	bx,ax				; bx = offset of vc structur

;* if not a PC console, don't hang around:
	cmp	word ptr es: [bx+24],0B800h	;* color?
	 je	keep_going			;*
	cmp	word ptr es: [bx+24],0B000h	;* mono?
	 jne	exitq				;* no...get outa here.
keep_going:					;*
	mov	ax,[bp+4]
	cmp	ax,0				; ax = getorfree
	je	getq				; if getorfree != 0
freeq:						;    then free it
	mov	al,0
	xchg	byte ptr es: [bx+52],al		;         clear semaphore
	jmp	exitq
getq:						;    else get it
	mov	al,0ffh
	xchg	byte ptr es: [bx+52],al		;         try to set semaphore
	cmp	al,0ffh
	je	getq
exitq:

	pop	es				; restore es
	pop	ds				; restore ds
						; c exit protocol
	lea	si,[bp-4]
	pop	di
	pop	si
	pop	bp
	ret
;
;
;	set up for xios call
;
xios_setup:
	mov	cl,s_sysdat
	int	bdos				; get system data seg
	mov	cs:[entry_seg],es			; and save for entry

	mov	cl,p_pdadr
	int	bdos				; get proc des address
	mov	ax,es:[bx+uda]			; fetch the uda
	mov	cs:[uda_seg],ax			;   and save for entry
	ret
;
;	make xios call
;
xios_call:
	push	es
	push	ds
	mov	es,cs:[uda_seg]			; user data area
	mov	ds,cs:[entry_seg]			; XIOS 8080 model
	call	dword ptr cs:[entry_off]			; to XIOS back door
	pop	ds
	pop	es
	ret
;
;
;	XIOS back door entry point variables
;
entry_off	dw	0C03H			; usual XIOS entry
entry_seg	dw 1 dup (0)			; filled by sys call

uda_seg		dw 1 dup (0)			; for es at entry
;
;
code ends
	END

