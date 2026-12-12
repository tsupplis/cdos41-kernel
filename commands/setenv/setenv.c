/* Native CDOS SETENV. Use the original command tail so values retain spaces,
 * quotes and case. Aztec's regular argv startup would tokenize that input. */
#include <string.h>
#include "setenv.h"

extern int bdos(int function, int argument);

static char environment[ENV_MAX];
static char replacement[ENV_MAX];

static void line(const char *text)
{
    while (*text)
        bdos(2, (unsigned char)*text++);
    bdos(2, '\r');
    bdos(2, '\n');
}

static void command(char *name)
{
    char *value, *end;
    const char *entry;
    int capacity, found;

    while (*name == ' ' || *name == '\t')
        ++name;
    for (end = name; *end && *end != '='; ++end) {
        if ((unsigned char)*end <= ' ') {
            line("Invalid environment variable name.");
            return;
        }
        if (*end >= 'a' && *end <= 'z')
            *end -= 'a' - 'A';
    }
    value = NULL;
    if (*end == '=') {
        if (end == name) {
            line("Missing environment variable name.");
            return;
        }
        *end = '\0';
        value = end + 1;  /* Empty value deletes. Later '=' signs are data. */
    } else if (strcmp(name, "[HELP]") == 0) {
        line("SETENV [NAME[=value]]  (empty value removes NAME)");
        return;
    }

    capacity = envread(environment, sizeof environment);
    if (!capacity) {
        line("SETENV requires a supported Concurrent DOS environment.");
        return;
    }
    if (env_used(environment, capacity) < 0) {
        line("Invalid environment block; unchanged.");
        return;
    }
    if (value) {
        if (env_change(environment, replacement, capacity, name, value) < 0)
            line("Insufficient environment space; unchanged.");
        else
            envwrite(replacement);
        return;
    }

    found = 0;
    for (entry = environment; *entry; entry += strlen(entry) + 1) {
        if (!*name || env_matches(entry, name)) {
            line(entry);
            found = 1;
        }
    }
    if (*name && !found)
        line("Environment variable not found.");
}

/* Aztec sets up DS and the stack before Croot. The initial DMA contains a
 * length byte and at most 127 command bytes, without a trailing NUL. */
void Croot(void)
{
    char tail[128];
    const unsigned char *dma;
    int length;

    dma = rawtail();
    length = dma[0] > 127 ? 127 : dma[0];
    memcpy(tail, dma + 1, length);
    tail[length] = '\0';
    command(tail);
    bdos(0, 0);
}
