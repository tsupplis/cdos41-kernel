/* Capture what PRINTMGR actually sends to SPL. Leave ordinary file I/O and
 * the command-line runtime in place. Each invocation gets its own directory. */
#include <stdio.h>
#include <fcntl.h>
#include "spool.h"
#include "spldef.h"
#include "cpmcall.h"
extern struct xdos_qpb splin, splout;
extern struct s_spl splbuf;
static int fd = -1;
static unsigned reply;

unsigned XDOS(unsigned fn, unsigned arg)
{
    struct s_spl *packet;
    if (fn == Q_WRITE && arg == (unsigned)&splin) {
        packet = (struct s_spl *)splin.bfptr_qp;
        if (packet->cmd_spl == 0)
            fd = open("result.bin", O_RDWR | O_CREAT | O_TRUNC, 0);
        if (packet->cmd_spl == 1) {
            if (packet->byt_spl > sizeof(packet->dat_spl)) {
                puts("Oversize packet");
                return 1;
            }
            if (write(fd, packet->dat_spl, packet->byt_spl) != packet->byt_spl)
                return 1;
        }
        if (packet->cmd_spl == 2) puts("Sent delete");
        if (packet->cmd_spl == 7) {
            close(fd);
            fd = open("fail.end", 0);
            if (fd >= 0) { close(fd); reply = 2; }
        }
    } else if (fn == Q_READ && arg == (unsigned)&splout)
        splbuf.cmd_spl = reply;
    return 0;
}
