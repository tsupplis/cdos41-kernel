/* MENUSUB.C - subroutines for menus					    */

/*			    Copyright (c) 1984	RTEK Inc.		    */
/*						2265 E. Becker Lane	    */
/*						Phoenix, Arizona 85028	    */
/*						(602) 867-9336		    */

/*** INCLUDE FILES **********************************************************/

#include <stdio.h>
#include "portab.h"
#include <ctype.h>
#include "menu.h"

/*** DEFINES ****************************************************************/

/* definitions for expand, display, compress */

#define METACHAR 0x1b		    /* the escape character */
#define BKGATTRMASK 0x0070
#define FGNDATTRMASK 0x0007
#define BLINKBIT 0x0080
#define BRIGHTBIT 0x0008
#define IBMSTDATTR 0x0007
#define IBMREVATTR 0x0070
#define BREAKEVEN 3

#define SCREENSIZE 1920 * 2		/* size of virtual console */

#define BLACKATTR 0x0000
#define BLUEATTR 0x0001
#define GREENATTR 0x0002
#define REDATTR 0x0004
#define CYANATTR 0x0003
#define MAGENTAATTR 0x0005
#define YELLOWATTR 0x0006
#define WHITEATTR 0x0007
#define UNDERSCOREATTR 0x0001

/*** STRUCTURE DECLARATIONS ************************************************/

/*** EXTERNAL FUNCTION DECLARATIONS ****************************************/

EXTERN	LONG	lseek();
EXTERN	WORD	read();
EXTERN	WORD	write();
EXTERN	VOID	WM_MXQ();
EXTERN	VOID	wm_sync();
EXTERN	VOID	update_phys();

/*** EXTERNAL VARIABLES ****************************************************/

/*** GLOBAL VARIABLES ******************************************************/

/*** SUB FUNCTIONS *********************************************************/

/*** ReaD and verify the menu DIRectory ************************************/

WORD	rd_dir( fd , menu_dir, menu_rec )

	WORD	fd;		/* file pointer */
	BYTE	*menu_dir;	/* pointer to directory area */
	BYTE	*menu_rec;	/* record numbers of menus   */
{
	WORD	i,j;		/* temps */
	WORD	ret;		/* temp */
	LONG	lret;		/* lseek return */
	LONG	lzero = 0;	/* a long zero */

    lret = lseek( fd, lzero, 0);	/* get to start of file */
    if (lret < 0)
	return (FAILURE);

    ret = read( fd, menu_dir, DIRSIZE);  /* read in the directory */
    if ( ret < DIRSIZE )
	return (FAILURE);

    *(menu_dir + DIRSIZE) = '\0';	 /* terminate the string */

    ret = read( fd, menu_rec, WORD_SIZE * DIRCOUNT );	/* read pointers */
    if (ret < WORD_SIZE * DIRCOUNT )
	return (FAILURE);

    return(SUCCESS);
}

/*** WRite DIRectory back to the menu file ***********************************/

WORD	wr_dir( fd, menu_dir, menu_rec )
	WORD	fd;			/* menu file pointer */
	BYTE	*menu_dir;		/* pointer to directory */
	BYTE	*menu_rec;		/* menu record numbers */
{
	WORD	ret;			/* function return temp */
	LONG	lret;			/* lseek function return */
	LONG	lzero = 0;		/* a long zero */

    lret = lseek( fd, lzero, 0 );		/* point to start of file */
    if (lret < 0)
	return(FAILURE);		/* return if seek bad */

    ret = write(fd, menu_dir, DIRSIZE);
    if (ret < DIRSIZE )
	return(FAILURE);

    ret = write(fd, menu_rec, WORD_SIZE * DIRCOUNT );
    if ( ret < WORD_SIZE * DIRCOUNT )
	return(FAILURE);

    return(SUCCESS);
}

/* A new menu directory occupies eight complete CP/M records. Fill the
 * last record explicitly so the runtime's text EOF padding stays out. */
WORD new_dir(WORD fd, BYTE *names, WORD *records)
{
    static BYTE padding[REC_SIZE - (DIRSIZE + WORD_SIZE * DIRCOUNT) % REC_SIZE];
    if (wr_dir(fd, names, records) == FAILURE)
        return FAILURE;
    return write(fd, padding, sizeof(padding)) == sizeof(padding) ? SUCCESS : FAILURE;
}

/*** ReaD MeNU from menu file *************************************************/

/* A screen is a NUL-terminated sequence of literals and ESC,count,byte
 * runs. Check both lengths before any display or expansion routine uses it. */
static WORD valid_screen(BYTE *screen, UWORD size)
{
    UWORD i, cells;
    cells = 0;
    for (i = 0; i + 1 < size; ++i) {
        if (screen[i] == 0)
            return FALSE;
        if (screen[i] == METACHAR) {
            if (i + 3 >= size || !screen[i+1] || !screen[i+2])
                return FALSE;
            cells += (UBYTE)screen[i+1];
            i += 2;
        } else
            ++cells;
        if (cells > SCREEN_SIZE)
            return FALSE;
    }
    return screen[size-1] == 0;
}

WORD rd_mnu(WORD fd, struct menu *mp, WORD menu_rec)
{
    WORD i;
    UWORD len, total;

    if (menu_rec < (DIRSIZE + WORD_SIZE * DIRCOUNT + REC_SIZE - 1) / REC_SIZE ||
        lseek(fd, (LONG)REC_SIZE * menu_rec, 0) < 0)
        return FAILURE;

    /* The fixed disk header ends before the in-memory command pointers.
     * Read its fields explicitly to keep host structure padding irrelevant. */
    if (read(fd, &mp->rec_len, 2) != 2 ||
        read(fd, &mp->esc_enable, 1) != 1 ||
        read(fd, &mp->enter_enable, 1) != 1 ||
        read(fd, &mp->save_drive, 1) != 1 ||
        read(fd, &mp->save_user, 1) != 1 ||
        read(fd, &mp->save_path, 1) != 1 ||
        read(fd, &mp->save_map, 1) != 1 ||
        read(fd, mp->menu_spare, 16) != 16 ||
        read(fd, mp->cmd_types, 16) != 16 ||
        read(fd, mp->cmd_len, 32) != 32)
        return FAILURE;

    total = 74;  /* fixed header plus screen length */
    for (i = 0; i < 16; ++i) {
        len = mp->cmd_len[i];
        if (len > 129)
            return FAILURE;
        mp->cmd_text[i][0] = 0;
        if (len && (read(fd, mp->cmd_text[i], len) != len ||
                    mp->cmd_text[i][len-1] != 0))
            return FAILURE;
        total += len;
    }
    if (read(fd, &mp->scr_len, 2) != 2)
        return FAILURE;
    len = mp->scr_len;
    if (!len || len > SCREEN_SIZE + 1 || total + len != mp->rec_len ||
        read(fd, mp->screen, len) != len || !valid_screen(mp->screen, len))
        return FAILURE;
    return SUCCESS;
}

/*** WRite MeNU to menu file ************************************************/

WORD	wr_mnu(fd, mp )     /* returns menu record number or zero if fail */

	WORD	fd;			    /* menu file pointer */
struct	menu	*mp;			    /* menu pointer */
{
	WORD	menu_rec;		    /* record number of menu */
	WORD	ret;			    /* function return temp  */
	LONG	lret;			    /* lseek function return */
	WORD	i,j;			    /* temps */

    ret = c_wr_init();			    /* init for write operation */

    lret = lseek(fd, (LONG) 0, 2 ); /* position file to EOF */
    if ( lret < 0 )
	return (0);
    menu_rec = lret / REC_SIZE; 	      /* compute record number */
    lret = lseek(fd, (LONG) menu_rec * REC_SIZE, 0 ); /* reposn file */


			/* Compute Menu Record Length	*/
    if (lret < 0)
        return 0;
    mp->rec_len = 74;			/* length of fixed portions:	*/
					/*  2  record length		*/
					/*  6  length of flags		*/
					/* 16  length of spare space	*/
					/* 16  length of cmd types	*/
					/* 32  lengths of commands	*/
					/*  2  length of screen 	*/

    for (i = 0; i < 16; i++)		      /* determine command lengths */
    {
	mp->cmd_len[i] = srink(mp->cmd_text[i]);    /* scrink and get len */
	mp->rec_len += mp->cmd_len[i];		    /* add to record len  */
    }

    /* Read, clear and edit paths already supply an encoded screen. */
    mp->rec_len += mp->scr_len; 		    /* add length to total */

    ret = c_write( fd, &(mp->rec_len), 2 );   /* write rec len to the file */
    if ( ret < 0 )
	return (0);

    ret = c_write( fd, &(mp->esc_enable), 1); /* write flags */
    if ( ret < 0 )
	return (0);

    ret = c_write( fd, &(mp->enter_enable), 1);
    if ( ret < 0 )
	return (0);

    ret = c_write( fd, &(mp->save_drive), 1);
    if ( ret < 0 )
	return (0);

    ret = c_write( fd, &(mp->save_user), 1);
    if ( ret < 0 )
	return (0);

    ret = c_write( fd, &(mp->save_path), 1);
    if ( ret < 0 )
	return (0);

    ret = c_write( fd, &(mp->save_map), 1);
    if ( ret < 0 )
	return (0);

    ret = c_write( fd, &(mp->menu_spare), 16);
    if ( ret < 0 )
	return (0);

    ret = c_write( fd, &(mp->cmd_types[0]), 16 ); /* write command types */
    if ( ret < 0 )
	return (0);

    ret = c_write( fd, &(mp->cmd_len[0]), 32);	/* write command lengths */
    if ( ret < 0 )
	return (0);

    for (i = 0; i < 16; i++)			    /* write commands */
    {
	ret = c_write( fd, mp->cmd_text[i], mp->cmd_len[i] );
	if ( ret < 0 )
	    return (0);
    }
    ret = c_write( fd, &(mp->scr_len), 2 );	      /* write screen length */
    if ( ret < 0 )
	return (0);

    ret = c_write( fd, mp->screen, mp->scr_len);	 /* write screen */
    if ( ret < 0 )
	return (0);

    if (c_wr_buf(fd) == FAILURE)
        return 0;
    return (menu_rec);				/* return menu record number */
}

/*  Some subroutines to block all write i/o to 128 byte blocks */

GLOBAL	WORD	cur_count;
GLOBAL	BYTE	t_buf[129];

WORD	c_wr_init()
{
    cur_count = 0;
    return (0);
}

WORD	c_write(fd, buf, count)

	WORD	fd;
	BYTE	*buf;
	WORD	count;
{
	WORD	i;
	WORD	ret;

    for (i = 0; i < count; i++)
    {
	if (cur_count == 128 && c_wr_buf(fd) == FAILURE)
	    return FAILURE;
	t_buf[cur_count++] = *(buf + i);
    }
    return (count);
}

WORD	c_wr_buf(fd)

	WORD	fd;
{
	WORD	ret;

    ret = SUCCESS;
    if (cur_count && write(fd, t_buf, REC_SIZE) != REC_SIZE)
        ret = FAILURE;
    cur_count = 0;
    return(ret);
}

/*** ScRINK a string (truncate trailing blanks) ******************************/

WORD	srink(ptr)

	BYTE	*ptr;

{
	BYTE	*ptr0,*ptr1;		    /* temp string pointers */
	ptr0 = ptr;			    /* remember start of string */
	ptr1 = ptr - 1; 		    /* set so null string is null */
	while (*ptr != '\0')		    /* look for non blank till end */
	{
	    if ( *ptr != ' ')		    /* remember last non-blank */
		ptr1 = ptr;
	    ptr += 1;
	}
	*(++ptr1) = '\0';		    /* store new string terminator */
	return (ptr1 - ptr0 + 1);	    /* return string length incl 0 */
}

/*** COMPRESs the menu screen ************************************************/

WORD	compres( srce, dest )	       /* returns length of output string */

	BYTE	*srce;			    /* pointer to expanded screen */
	BYTE	*dest;			    /* pointer to compressed screen */
{
	WORD	i;			    /* temp */
	BOOLEAN not_done;		    /* while controller */
	BYTE	*outstr;		    /* temp output pointer */
	BYTE	prev_char = 0xff;	    /* previous char for repeat cnt */
	WORD	rpt_count = 0;		    /* number of prev_chars in a row */

    outstr = dest;
    not_done = TRUE;

    while ( not_done )
    {
	if ( prev_char == *srce && rpt_count < 255 )
	    rpt_count += 1;
	else
	{
	    if ( rpt_count > BREAKEVEN )
	    {
		*(outstr++) = METACHAR;
		*(outstr++) = (BYTE) rpt_count;
		*(outstr++) = prev_char;
	    }
	    else
		for (i = 0; i < rpt_count; i++)
		    *(outstr++) = prev_char;
	    rpt_count = 1;
	    prev_char = *srce;
	}   /* else */

	if (prev_char == '\0')
	    not_done = FALSE;

	srce += 1;

    }	/* while */

    *(outstr++) = '\0'; 		/* mark end of output string */
    return (outstr - dest);		/* return length incl 0 to caller */
}

/*** EXPAND the menu screen ************************************************/

WORD	expand( srce, dest )		   /* returns length of output string */

	BYTE	*srce;			    /* pointer to compressed screen */
	BYTE	*dest;			    /* pointer to return string */
{
	WORD	i;			    /* temp */
	BYTE	*outstr;		    /* temp output pointer */
	WORD	rpt_count;		    /* number of prev chars in a row */
	BYTE	c;			    /* temp character */

    outstr = dest;

    while ( *srce )
    {
	if (*srce == METACHAR)
	{
	    rpt_count = (UBYTE)*(++srce);
	    c = *(++srce);
	    while (rpt_count-- > 0)
		*(outstr++) = c;
	}
	else
	    *(outstr++) = *srce;
	srce += 1;
    }	/* while */

    srce = dest + SCREEN_SIZE;		/* where to store \0  */
    while (outstr < srce)
	{
	*outstr++ = ' ';		/* blank out the rest */
	}
    *outstr = '\0';			/* mark end of output screen */
    return (SCREEN_SIZE);		/* return length to caller */
}

/*** DISPLAY the menu screen ************************************************/

WORD	display( ptr )			    /* returns attribute character */

	BYTE	*ptr;			    /* pointer to compressed screen */
{
EXTERN	WORD	vc_segment;		    /* seg addr of our virt screen */
EXTERN	BOOLEAN is_mono;		    /* true if monochrome monitor */
	WORD	i;			    /* temp */
	WORD	offset = 0;		    /* current screen offset */
	WORD	attr = IBMSTDATTR;	    /* current attribute */
	WORD	blank_count = 0;	    /* number of buffered blanks */
	BOOLEAN rev_video = FALSE;	    /* reverse video mode */
	BOOLEAN under_score = FALSE;	    /* underscore mode switch */
	BOOLEAN not_done = TRUE;	    /* while controller */

    while ( not_done )
    {
	switch ( *ptr )
	{
	case '\\':			  /* toggle reverse video */
	    attr = (attr & ~(BKGATTRMASK | FGNDATTRMASK) )
			 | ((attr & BKGATTRMASK) >> 4)
			 | ((attr & FGNDATTRMASK) << 4);
	    blank_count += 1;		    /* increment buffered blanks */
	    break;

	case '_':			  /* toggle underscore */
	    blank_count += 1;		    /* increment buffered blanks */
	    if (is_mono == FALSE)
		break;
	    if (under_score)
	    {
		attr = attr & ~(BKGATTRMASK | FGNDATTRMASK) ;
		attr = attr | IBMSTDATTR;	   /* if on, set off */
		under_score = FALSE;
	    }
	    else
	    {
		attr = attr & ~(BKGATTRMASK | FGNDATTRMASK) ;
		attr = attr | UNDERSCOREATTR;	   /* if off, set on */
		under_score = TRUE;
	    }
	    break;

	case '}':			  /* toggle bright */
	    attr = attr ^ BRIGHTBIT;	    /* set/reset the attribute bit */
	    blank_count += 1;		    /* incr buffered blanks */
	    break;

	case '{':			  /* toggle blink */
	    attr = attr ^ BLINKBIT;	    /* set/reset blink bit */
	    blank_count += 1;		    /* incr number of buffered blanks */
	    break;

	case '|':			  /* set background color */
            if (!ptr[1]) {  /* incomplete colour control at end of screen */
                ++blank_count;
                break;
            }
	    ptr += 1;			    /* get to new attr char */
	    blank_count += 2;		    /* incr number of buffered blks */
	    if (is_mono)
		break;
	    if (isupper(*ptr))
		if ( blank_count > 0 )
		{
						/* output buffered blanks */
		    FREPEAT(' ', offset, blank_count, attr, vc_segment );
		    offset += ( blank_count << 1 );	/* incr screen offset */
		    blank_count = 0;			/* reset counter */
		}
	    attr = attr & ~BKGATTRMASK;     /* clear background attr */
					    /* set new bkg attr */
	    attr = attr | ( get_attr(*ptr,attr) << 4 );
	    break;

	case '~':			  /* set foreground color */
            if (!ptr[1]) {  /* incomplete colour control at end of screen */
                ++blank_count;
                break;
            }
	    ptr += 1;			    /* get to new attr char */
	    blank_count += 2;		    /* inc number of buffered blnks */
	    if (is_mono)
		break;
	    attr = attr & ~FGNDATTRMASK;    /* clear foreground attr */
	    attr = attr | ( get_attr(*ptr,attr));/* set new fgnd attr */
	    break;

	case METACHAR:			  /* repeated character */
	    if ( blank_count > 0 )
	    {
					    /* output buffered blanks */
		FREPEAT(' ', offset, blank_count, attr, vc_segment );

		offset += ( blank_count << 1 );     /* incr screen offset */
		blank_count = 0;		    /* reset counter */
	    }
	    ptr += 1;			    /* get to character count */
	    i = (UBYTE)*ptr;		    /* get count to word */
	    ptr += 1;			    /* get to character */
	    FREPEAT(*ptr, offset, i, attr, vc_segment ); /* put them out */
	    offset += ( i  << 1 );	    /* incr screen offset */
	    break;


/*  This is the slow way, should just keep tract of the number */
/*  of regular characters, then when a non-regular is found, do */
/*  just one call to FDRAW */

	default:			    /* regular characters */
	    if ( blank_count > 0 )
	    {
					    /* output buffered blanks */
		FREPEAT(' ', offset, blank_count, attr, vc_segment );

		offset += ( blank_count << 1 );     /* incr screen offset */
		blank_count = 0;		    /* reset counter */
	    }

	    if ( *ptr == '\0' )
	    {
		not_done = FALSE;
		break;
	    }

	    FREPEAT(*ptr, offset, 1, attr, vc_segment ); /* output the char */
	    offset += 2;		    /* increment screen offset */
	    break;
	}   /* switch */

	ptr += 1;

    }	/* while */

/*  if ( offset <= SCREENSIZE ) 	    /* clear the rest of the scrn */
/*   FREPEAT (' ', offset, (SCREENSIZE - offset + 2 ) / 2, attr, vc_segment);*/
    return (attr);			    /* return attr to caller */
}

/*** GET ATTRibute from letter on screen **************************************/

WORD	get_attr(ch,attr)
	BYTE	ch;
	WORD	attr;			/* return if error */
{
    switch(ch)
    {
    case 'k':				  /* black */
    case 'K':				  /* black */
	return (BLACKATTR);

    case 'b':				  /* blue  */
    case 'B':				  /* blue  */
	return (BLUEATTR);

    case 'g':				  /* green */
    case 'G':				  /* green */
	return (GREENATTR);

    case 'r':				  /* red   */
    case 'R':				  /* red   */
	return (REDATTR);

    case 'c':				  /* cyan  */
    case 'C':				  /* cyan  */
	return (CYANATTR);

    case 'm':				  /* magenta */
    case 'M':				  /* magenta */
	return (MAGENTAATTR);

    case 'y':				  /* yellow */
    case 'Y':				  /* yellow */
	return (YELLOWATTR);

    case 'w':				  /* white */
    case 'W':				  /* white */
	return (WHITEATTR);

    default:
	return(attr);
	break;
    break;
    }	/* switch */
}

/*** FiND MeNU name in directory, return index (0 relative, -1 if none ) *****/

WORD	fnd_mnu( menu_dir, menu_name )

	BYTE	*menu_dir;		/* menu directory */
	BYTE	*menu_name;		/* zero terminated menu name */
{
    BYTE padded[DIRNAMELEN];
    WORD i;
    for (i = 0; i < DIRNAMELEN; ++i)
        padded[i] = *menu_name ? *menu_name++ : ' ';
    if (*menu_name)
        return -1;
    for (i = 0; i < DIRSIZE; i += DIRNAMELEN)
        if (!memcmp(menu_dir + i, padded, DIRNAMELEN))
            return i / DIRNAMELEN;
    return ( -1 );			/* fail */
}

/*** DELete MeNU - delete a menu from the directory ***************************/

VOID	del_mnu( menu_dir, menu_num )
	BYTE	*menu_dir;		    /* the menu directory */
	WORD	menu_num;		    /* the zero relative index */
{
	WORD	i,j;			    /* temps */

    i = menu_num * DIRNAMELEN;		/* starting index of dir entry */
    for (j = 0; j < DIRNAMELEN; j++)
	menu_dir[i++] = ' ';
    return;
}

/*** UPDate DIR - store new menu name in directory ***************************/

VOID	upd_dir( menu_dir, menu_num, menu_name )
	BYTE	*menu_dir;		    /* the menu directory */
	WORD	menu_num;		    /* the zero relative index */
	BYTE	*menu_name;		    /* the new menu name  */
{
	WORD	i,j;			    /* temps */

    i = menu_num * DIRNAMELEN;		/* starting index of dir entry */
    for (j = 0; j < DIRNAMELEN; j++)
    {
	if ( *menu_name != '\0' )
	    menu_dir[i++] = *(menu_name++);
	else
	    menu_dir[i++] = ' ';
    }
    return;
}

/*** CLeaR MeNU (setup for new menu) ****************************************/

VOID	clr_mnu(mp)
struct	menu	*mp;			    /* the menu */
{
	WORD	i,j;			    /* temps */

    mp->rec_len = 0;
    mp->esc_enable = 'N';
    mp->enter_enable = 'N';
    mp->save_drive = 'N';
    mp->save_user = 'N';
    mp->save_path = 'N';
    mp->save_map = 'N';
    for (i = 0; i < 16; i++)		    /* command types & text */
    {
	mp->cmd_types[i] = ' ';
	for (j = 0; j < 128; j++)
	    *(mp->cmd_text[i] + j) = ' ';
	*(mp->cmd_text[i] + 128) = '\0';
    }
    for (i = 0; i < 1920; i++)		    /* screen */
	*(mp->screen + i) = ' ';
    *(mp->screen + 1920) = '\0';
    mp->scr_len = compres(mp->screen, mp->screen);

    return;
}
                                                                                                                                                                                                   