/* Operations on DOS environment blocks. All sizes include the final NULs. */
#include <string.h>
#include "setenv.h"

static char upper_ascii(char c)
{
    return c >= 'a' && c <= 'z' ? c - ('a' - 'A') : c;
}

int env_matches(const char *entry, const char *name)
{
    while (*name && upper_ascii(*entry) == upper_ascii(*name)) {
        ++entry;
        ++name;
    }
    return !*name && *entry == '=';
}

/* Bound every subsequent string walk, including when PCTMP returns a
 * damaged block. A single leading NUL cannot introduce a nonempty entry. */
int env_used(const char *block, int capacity)
{
    int i;

    if (capacity < 2 || capacity > ENV_MAX || (!block[0] && block[1]))
        return -1;
    for (i = 1; i < capacity; ++i) {
        if (!block[i - 1] && !block[i])
            return i + 1;
    }
    return -1;
}

/* Source and destination must be distinct. Preserve unrelated entries in
 * order, remove every old match, and append one replacement unless deleting.
 * The caller commits the scratch buffer only after this function succeeds. */
int env_change(const char *block, char *out, int capacity,
               const char *name, const char *value)
{
    const char *entry;
    int length, used = 0;

    if (env_used(block, capacity) < 0)
        return -1;
    for (entry = block; *entry; entry += length) {
        length = strlen(entry) + 1;
        if (!env_matches(entry, name)) {
            memcpy(out + used, entry, length);
            used += length;
        }
    }

    if (*value) {
        /* Reserve '=', the entry terminator, and the block terminator. */
        if (strlen(name) + strlen(value) + 3 > (unsigned)(capacity - used))
            return -1;
        while (*name)
            out[used++] = upper_ascii(*name++);
        out[used++] = '=';
        length = strlen(value) + 1;
        memcpy(out + used, value, length);
        used += length;
    }
    memset(out + used, 0, capacity - used);
    return 0;
}
