;/*	WMCA.A86		08/13/83	LEE JAY LORENZEN	*/
code segment word public 'code'
        assume cs:code



	PUBLIC	GENCOPY_
	PUBLIC	GENALT_
;
;General Purpose Copy Routine
;
;	GENCOPY_(psrc, pdest, num_rows, num_cols)
;
;	struct ca_parm
;	{
;	WORD	ch_offset	[bx+0]
;	WORD	ch_segment	[bx+2]
;	WORD	attr_offset	[bx+4]
;	WORD	attr_segment	[bx+6]
;	WORD	ch_coladj	[bx+8]
;	WORD	attr_coladj	[bx+10]
;	WORD	ch_rowadj	[bx+12]
;	WORD	attr_rowadj	[bx+14]
;	}
;
GENCOPY_:
						;  [sp] = return addr
						; 2[sp] = offset psrc
						; 4[sp] = offset pdest
						; 6[sp] = num_rows
						; 8[sp] = num_cols
	push	bp
	mov	bp,sp
	push	si
	push	di
						; [bp+4] = offset psrc
						; [bp+6] = offset pdest
						; [bp+8] = num_rows
						; [bp+10] = num_cols
						; save es
	push	es
	mov	dx,[bp+8]			; dx = num_rows (loop counter)
gc_nxt_row:
	mov	cx,[bp+10]			; cx = num_cols (loop counter)
gc_nxt_col:
						; GET ah = character
	mov	bx,[bp+4]			; bx = offset of psrc
	les	di,[bx]				; es = ch_seg, di = ch_offset
	mov	ah,es:[di]			; ah = character
	add	di,[bx+8]			; di += ch column adjust amount
	mov	[bx],di				; ch_offset = di
						; GET al = attribute
	les	di,[bx+4]			; es = at_seg, di = at_offset
	mov	al,es:[di]			; al = attribute
	add	di,[bx+10]			; di += at column adjust amount
	mov	[bx+4],di			; at_offset = di
						; PUT ah = character 
	mov	bx,[bp+6]			; bx = offset of pdest
	les	di,[bx]				; es = ch_seg, di = ch_offset
	mov	es:[di],ah			; store ah = character
	add	di,[bx+8]			; di += ch column adjust amount
	mov	[bx],di				; ch_offset = di
						; PUT al = attribute
	les	di,[bx+4]			; es = at_seg, di = at_offset
	mov	es:[di],al			; store al = attribute
	add	di,[bx+10]			; di += at column adjust amount
	mov	[bx+4],di			; at_offset = di
						; DONE WITH ONE COL's WORTH
	loop	gc_nxt_col			; if (--num_cols > 0) go again
						; DONE WITH ONE ROW's WORTH
	dec	dx				; if (num_rows-- == 0)
	jz	gc_all_done			;   then all done
						;   else adjust to next row
						; ADJUST to next SRC ROW
	mov	bx,[bp+4]			; bx = psrc
	mov	di,[bx]				; di = ch_offset
	add	di,[bx+12]			; di += ch row adjust amount
	mov	[bx],di				; ch_offset = di
	mov	di,[bx+4]			; di = at_offset
	add	di,[bx+14]			; di += at row adjust amount
	mov	[bx+4],di			; at_offset = di
						; ADJUST to next DEST ROW
	mov	bx,[bp+6]			; bx = pdest
	mov	di,[bx]				; di = ch_offset
	add	di,[bx+12]			; di += ch row adjust amount
	mov	[bx],di				; ch_offset = di
	mov	di,[bx+4]			; di = at_offset
	add	di,[bx+14]			; di += at row adjust amount
	mov	[bx+4],di			; at_offset = di
						; GO DO NEXT ROW
	jmp	gc_nxt_row
gc_all_done:
						;restore es
	pop	es
						; c exit protocol
	lea	si,[bp-4]
	pop	di
	pop	si
	pop	bp
	ret
;
;General Purpose Alter Routine
;
;	GENALT_(pdest, num_rows, num_cols, chat_and, chat_xor)
;
;	struct ca_parm
;	{
;	WORD	ch_offset	[bx+0]
;	WORD	ch_segment	[bx+2]
;	WORD	attr_offset	[bx+4]
;	WORD	attr_segment	[bx+6]
;	WORD	ch_coladj	[bx+8]
;	WORD	attr_coladj	[bx+10]
;	WORD	ch_rowadj	[bx+12]
;	WORD	attr_rowadj	[bx+14]
;	}
;
GENALT_:
						;  [sp] = return addr
						; 2[sp] = offset pdest
						; 4[sp] = num_rows
						; 6[sp] = num_cols
						; 8[sp] = chat_and
						; 10[sp] = chat_xor
	push	bp
	mov	bp,sp
	push	si
	push	di
						; [bp+4] = offset pdest
						; [bp+6] = num_rows
						; [bp+8] = num_cols
						; [bp+10] = chat_and
						; [bp+12] = chat_xor
	push	es				; save es
	mov	bx,[bp+4]			; bx = offset of pdest
	mov	dx,[bp+6]			; dx = num_rows (loop counter)
ga_nxt_row:
	mov	cx,[bp+8]			; cx = num_cols (loop counter)
ga_nxt_col:
						; GET ah = character
	les	di,[bx]				; es = ch_seg, di = ch_offset
	mov	ah,es:[di]			; ah = character
	push	di				; save ch_offset
	push	es				; save ch_seg
						; GET al = attribute
	les	di,[bx+4]			; es = at_seg, di = at_offset
	mov	al,es:[di]			; al = attribute
						; ALTER char and attribute
	and	ax,[bp+10]			; ax = chat & chat_and
	xor	ax,[bp+12]			; ax = ax ^ chat_xor
						; PUT al = attribute
	mov	es:[di],al			; store attribute
	add	di,[bx+10]			; di += at column adjust amount
	mov	[bx+4],di			; at_offset = di
						; PUT ah = character
	pop 	es				; restore ch_seg
	pop	di				; restore ch_offset
	mov	es:[di],ah			; store ah = character
	add	di,[bx+8]			; di += ch column adjust amount
	mov	[bx],di				; ch_offset = di
						; DONE WITH ONE COL's WORTH
	loop	ga_nxt_col			; if (--num_cols > 0) go again
						; DONE WITH ONE ROW's WORTH
	dec	dx				; if (num_rows-- == 0)
	jz	ga_all_done			;   then all done
						;   else adjust to next row
						; ADJUST to next DEST ROW
	mov	bx,[bp+4]			; bx = pdest
	mov	di,[bx]				; di = ch_offset
	add	di,[bx+12]			; di += ch row adjust amount
	mov	[bx],di				; ch_offset = di
	mov	di,[bx+4]			; di = at_offset
	add	di,[bx+14]			; di += at row adjust amount
	mov	[bx+4],di			; at_offset = di
						; GO DO NEXT ROW
	jmp	ga_nxt_row
ga_all_done:
						;restore es
	pop	es
						; c exit protocol
	lea	si,[bp-4]
	pop	di
	pop	si
	pop	bp
	ret

code ends
        end
