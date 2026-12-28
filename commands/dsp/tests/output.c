/* Drive the production DSP through the queue and multirecord BDOS interface.
 * Each submission prints twice, including a rewind and progress replies. */
#include "spldef.h"
#include "cpmcall.h"
#include <string.h>

extern struct s_spl dspbuf;
extern UBYTE dma_buf[];
static unsigned sizes[] = {1, 128, 896, 897, 1023, 1024, 1025, 2048};
static unsigned job, bytes, reads, printed, copies, failures;
static int submitting = 1;

UWORD XDOS(unsigned fn, unsigned arg)
{
    struct s_sst info;
    unsigned remaining, records, i;
    unsigned *block;
    if (fn == Q_READ) {
        memset(&dspbuf, 0, sizeof(dspbuf));
        if (job == sizeof(sizes)/sizeof(sizes[0]))
            dspbuf.cmd_spl = 10;
        else if (submitting) {
            bytes = sizes[job];
            memset(&info, 0, sizeof(info));
            info.osize = (bytes + 127) / 128;
            info.dma_cnt = bytes % 128;
            info.rcopies = 2;
            memcpy(dspbuf.dat_spl, &info, sizeof(info));
            submitting = 0;
            copies = 0;
        } else
            dspbuf.cmd_spl = 1;
    } else if (fn == F_READRAND) {
        reads = printed = 0;
    } else if (fn == F_READ) {
        remaining = (bytes + 127) / 128 - reads;
        records = remaining < 8 ? remaining : 8;
        for (i = 0; i < records * 128; ++i)
            dma_buf[i] = (reads * 128 + i) % 251;
        reads += records;
        return records < 8 ? (records << 8) | 1 : 0;
    } else if (fn == L_WRITEBLK) {
        block = (unsigned *)arg; /* offset, segment, byte count */
        if (block[2] > 1024 || block[0] != (unsigned)dma_buf)
            ++failures;
        else for (i = 0; i < block[2]; ++i)
            if (dma_buf[i] != (printed+i) % 251) ++failures;
        printed += block[2];
    } else if (fn == Q_WRITE && dspbuf.cmd_spl == 0x11 &&
               dspbuf.sta_spl == 1) {
        if (printed != bytes) ++failures;
        ++copies;
    } else if (fn == Q_WRITE && dspbuf.cmd_spl == 0x10 && !dspbuf.sta_spl) {
        if (copies != 2) ++failures;
        ++job;
        submitting = 1;
    } else if (!fn) {
        bdos(9, failures ? "FAIL: printer bytes$" : "PASS: 16 printer copies$");
        bdos(0, 0);
    }
    return 0;
}
