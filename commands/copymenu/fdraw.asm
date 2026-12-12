;/*	FDRAW.A86  -  Routines to draw directly to the vc image 	*/

;/*		 Copyright (c) 1984  RTEK Inc.		       */
;/*				     2265 E. Becker Lane       */
;/*				     Phoenix, Arizona 85028    */
;/*				     (602) 867-9336	       */
;	last mod:  4 MAR 85...JMB...serial console support
;	new source lines marked by ;*

code segment word public 'code'
        assume cs:code

;*	PUBLIC	FDRAW
;*	PUBLIC	FREPEAT
	PUBLIC	SDRAW_
	PUBLIC	SQ_FDRAW_	;*
	PUBLIC	SQ_FREPEAT_	;*

C_WRITEBLK	equ 06fh

;/*		Store character string w/fixed attribute to dest w/attributes */
;
;	FDRAW ( string, offset, length, attr, vc_segment )
;		BYTE	string[];
;		WORD	offset;
;		WORD	length;
;		WORD	attr;
;		WORD	vc_segment;
;{
;*FDRAW:
SQ_FDRAW_:				;* new name
					; c entry protocol
	push	bp
	mov	bp,sp
	push	si
	push	di
					; Calling arguments:
					; 4[bp] = offset of source string
					; 6[bp] = offset in destination
					; 8[bp] = number of characters
					; 10[bp] = attribute byte
					; 12[bp] = destination segment

	push	es			; save es

	mov	si,[bp+4]		; get source offset
	mov	di,[bp+6]		; get destination offset
	mov	cx,[bp+8]		; get character count
	mov	ax,[bp+10]		; get attribute character
	mov	ah,al			; into high byte
	mov	es,[bp+12]		; get destination segment
	cld				; going forward
inner_lupe:
	lodsb				; load char in right
	test	al,0ffh 		; see if end of string
	jz	blank_rest		; if so, blank the rest
	stosw				; store word to vc_memory
	loop	inner_lupe		; lupe till dun

	pop	es			; restore users es
					; c exit protocol
	lea	sp,[bp-4]		; make stack rite
	pop	di
	pop	si
	pop	bp
	ret

;	End of "C" string found, store blanks the rest of the way

blank_rest:
	mov	al,' '			; set the character to a blank
	jmp	alt_entry		; join FREPEAT in progress

; /*		Store a char in contiguous memory locations w/attributes */
;
;	FREPEAT ( char, offset, length, attr, vc_segment )
;		BYTE	char;
;		WORD	offset;
;		WORD	length;
;		WORD	attr;
;		WORD	vc_segment;
;
;* FREPEAT:
SQ_FREPEAT_:				;new name
					; c entry protocol
	push	bp
	mov	bp,sp
	push	si
	push	di
					; Calling arguments:
					; 4[bp] = character
					; 6[bp] = offset in destination
					; 8[bp] = number of characters
					; 10[bp] = attribute
					; 12[bp] = destination segment

	push	es			; save es

	mov	al,[bp+4]		; get the character
	mov	di,[bp+6]		; get destination offset
	mov	cx,[bp+8]		; get character count
	mov	ah,[bp+10]		; get attribute character
	mov	es,[bp+12]		; get destination segment
	cld				; going forward
alt_entry:				; alternate entry

	rep stosw			; store words to vc_memory

	pop	es			; restore users es
					; c exit protocol
	lea	sp,[bp-4]		; make stack rite
	pop	di
	pop	si
	pop	bp
	ret

;/*		Perform a CP/M C_WRITEBLK call (Slow DRAW)    */
;
;	SDRAW ( string, data_seg, length )
;		BYTE	string[];
;		WORD	data_seg;
;		WORD	length;
;{
SDRAW_:
					; c entry protocol
	push	bp
	mov	bp,sp
	push	si
	push	di
					; Calling arguments:
					; 4[bp] = offset of source string
					; 6[bp] = data segment (not filled in)
					; 8[bp] = number of characters

	mov	cl,C_WRITEBLK		; CPM function number
	lea	dx,[bp+4]		; point to CHCB on stack
	mov	[bp+6],ds		; store data segment in CHCB
	int	0e0h			; call CPM
					; c exit protocol
	lea	sp,[bp-4]		; make stack rite
	pop	di
	pop	si
	pop	bp
	ret

code ends
	end
