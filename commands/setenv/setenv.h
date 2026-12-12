#ifndef SETENV_H
#define SETENV_H

#define ENV_MAX 1024

/* Entries are NAME=value strings followed by an extra NUL. Empty blocks
 * start with two NULs. A successful edit fills the unused capacity with zeros. */
int env_used(const char *block, int capacity);
int env_matches(const char *entry, const char *name);
int env_change(const char *block, char *out, int capacity,
               const char *name, const char *value);

const unsigned char *rawtail(void);

/* Native adapter. A successful read binds subsequent writes to the same
 * per-console block. Zero means no supported environment was found. */
int envread(char *block, int capacity);
void envwrite(const char *block);

#endif
