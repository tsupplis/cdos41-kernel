/* TREE - DOS Plus-style directory statistics for Concurrent DOS.
 * Native BDOS directory mapping keeps traversal private to this process.
 * Each row counts immediate regular files and their logical byte lengths;
 * children are listed depth first in on-disk order, not added to parents.
 */
#include <regs.h>
#include <string.h>

/* BDOS uses DS:DX for near pointers and returns its version in AX. */
static unsigned oscall(int fn, unsigned arg)
{
    union REGS regs;
    struct SREGS seg;
    segread(&seg);
    regs.x.ds = seg.ds;
    regs.x.es = seg.es;
    regs.x.cx = fn;
    regs.x.dx = arg;
    sysint(0xe0, &regs, &regs);
    return regs.x.ax;
}
static char fcb[36], dma[128];
static char pathname[68], childname[13];
static unsigned nextchild[33], pathend[33];
static int drive, failed;

static void text(const char *s)
{
    while (*s)
        oscall(2, *s++ & 255);
}
static void line(const char *s)
{
    text(s);
    text("\r\n");
}
static int upper(int c)
{
    return c >= 'a' && c <= 'z' ? c - 32 : c;
}
/* Bit 7 selects the CDOS directory mapping. Dot entries occupy the
 * filename field literally; a normal dot introduces the extension. */
static void clearfcb(const char *name, int special)
{
    int i;

    memset(fcb, 0, sizeof(fcb));
    fcb[0] = drive + 1 + (special ? 128 : 0);
    memset(fcb + 1, ' ', 11);
    if (special && (!strcmp(name, ".") || !strcmp(name, ".."))) {
        memcpy(fcb + 1, name, strlen(name));
        return;
    }
    i = 1;
    while (*name && i < 12) {
        if (*name == '.') {
            i = 9;
            name++;
        } else {
            fcb[i++] = upper(*name++);
        }
    }
}
static int change(const char *name)
{
    clearfcb(name, 1);
    return (oscall(15, (unsigned)fcb) & 255) == 0;
}
/* The native DIR command requests the media label with drive '?'. FAT
 * supplies a synthetic label even on an unnamed/empty volume. This public
 * search convention also works for mapped drives, without XIOS offsets.
 */
static int fatmedia(void)
{
    int i;
    clearfcb("", 0);
    for (i = 0; i < 128; i++)
        dma[i] = 0;
    fcb[0] = '?';
    oscall(26, (unsigned)dma);
    oscall(17, (unsigned)fcb);
    return (dma[0] & 255) == 32 && (dma[15] & 255) == 128;
}
static int first(int dirs)
{
    int i;
    clearfcb("", dirs);
    for (i = 1; i < 12; i++)
        fcb[i] = '?';
    oscall(26, (unsigned)dma);
    return oscall(17, (unsigned)fcb) & 255;
}
static int next(void)
{
    return oscall(18, (unsigned)fcb) & 255;
}
/* CDOS marks mapped FAT directories in both extent bytes. */
static int isdir(const char *e)
{
    return !(e[0] & 16) && e[16] == e[17] && (e[16] & 192) == 192;
}
static int regular(const char *e)
{
    return (unsigned char)e[0] < 16 && e[1] != '.';
}
static void namecopy(const char *e)
{
    int i, j;
    j = 0;
    for (i = 1; i < 9 && (e[i] & 127) != ' '; i++)
        childname[j++] = e[i] & 127;
    if ((e[9] & 127) != ' ') {
        childname[j++] = '.';
        for (i = 9; i < 12 && (e[i] & 127) != ' '; i++)
            childname[j++] = e[i] & 127;
    }
    childname[j] = 0;
}
/* Re-scan after a child: BDOS search state is not recursive. No directory
 * list or open file survives descent, so very wide directories use no heap.
 */
static int child(unsigned number)
{
    int slot;
    char *e;
    for (slot = first(1); slot != 255; slot = next()) {
        e = dma + 32 * slot;
        if (regular(e) && isdir(e)) {
            if (!number--) {
                namecopy(e);
                return 1;
            }
        }
    }
    return 0;
}
/* Format a 32-bit total backwards, inserting thousands separators. */
static void number(unsigned long value, int width)
{
    char digits[14];
    int i = 0, n = 0;
    do {
        if (n && n % 3 == 0)
            digits[i++] = ',';
        digits[i++] = '0' + value % 10;
        value /= 10;
        n++;
    } while (value);
    while (width > i) {
        text(" ");
        width--;
    }
    while (i)
        oscall(2, digits[--i]);
}

static void statistics(void)
{
    unsigned long bytes = 0, files = 0, size;
    char *e;
    int slot;
    for (slot = first(0); slot != 255; slot = next()) {
        e = dma + 32 * slot;
        if (regular(e) && !isdir(e)) {
            /* CDOS puts the little-endian FAT file length at offset 28. */
            size = (unsigned char)e[31];
            size = (size << 8) + (unsigned char)e[30];
            size = (size << 8) + (unsigned char)e[29];
            size = (size << 8) + (unsigned char)e[28];
            if (size > 0xffffffffUL - bytes) {
                line("TREE: directory size exceeds 32 bits.");
                failed = 1;
                return;
            }
            bytes += size;
            files++;
        }
    }
    number(bytes, 12);
    text(" ");
    number(files, 6);
    text("  ");
    line(pathname);
}
void main(int argc, char **argv)
{
    int depth, i, n, old;
    unsigned version;
    if (argc > 1 && (!strcmp(argv[1], "[HELP]") || !strcmp(argv[1], "/?"))) {
        line("TREE {d:}");
        line("List FAT directories, immediate file counts and byte sizes.");
        return;
    }
    drive = oscall(25, 0);
    if (argc > 2 ||
        (argc == 2 && (strlen(argv[1]) != 2 || argv[1][1] != ':' ||
                       upper(argv[1][0]) < 'A' || upper(argv[1][0]) > 'P'))) {
        line("Usage: TREE {d:}");
        return;
    }
    version = oscall(12, 0);
    /* BDOS 12 distinguishes Concurrent DOS and its compatible variants. */
    if ((version & 0xfd00) == 0x1400 && (version & 255) >= 0x41) {
        if (argc == 2)
            drive = upper(argv[1][0]) - 'A';
        old = oscall(25, 0);
        if ((oscall(14, drive) & 255) || !fatmedia()) {
            oscall(14, old);
            line("TREE requires a DOS/FAT disk.");
            return;
        }
    } else {
        line("TREE requires Concurrent DOS 4.1.");
        return;
    }
    clearfcb("", 1);
    if (oscall(16, (unsigned)fcb) & 255) {
        oscall(14, old);
        line("TREE: cannot open root directory.");
        return;
    }
    pathname[0] = 'A' + drive;
    pathname[1] = ':';
    pathname[2] = '\\';
    pathname[3] = 0;
    depth = 0;
    nextchild[0] = 0;
    pathend[0] = 3;
    line("       Space  Files  Path Name");
    statistics();
    while (!failed) {
        if (child(nextchild[depth]++)) {
            n = strlen(childname);
            i = strlen(pathname);
            if (depth == 32 || i + n + (depth != 0) >= 68) {
                line("TREE: path exceeds 67 characters.");
                failed = 1;
                break;
            }
            if (!change(childname)) {
                line("TREE: cannot enter directory.");
                failed = 1;
                break;
            }
            if (depth)
                pathname[i++] = '\\';
            strcpy(pathname + i, childname);
            depth++;
            nextchild[depth] = 0;
            pathend[depth] = strlen(pathname);
            statistics();
        } else {
            if (!depth)
                break;
            if (!change("..")) {
                line("TREE: cannot return to parent.");
                break;
            }
            depth--;
            pathname[pathend[depth]] = 0;
        }
    }
    oscall(14, old);
}
