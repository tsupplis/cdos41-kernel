#include <assert.h>
#include <string.h>
#include "setenv.h"

static char snapshot[ENV_MAX];
static char output[ENV_MAX];

static void expect_edit(const char *name, const char *value, int capacity,
                        const char *expected, int length)
{
    int i;

    memset(output, '!', sizeof output);
    assert(env_change(snapshot, output, capacity, name, value) == 0);
    assert(memcmp(output, expected, length) == 0);
    for (i = length; i < capacity; ++i)
        assert(output[i] == 0);
    if (capacity < ENV_MAX)
        assert(output[capacity] == '!');
}

/* Link the real command to an in-memory native adapter. Count commits so a
 * diagnostic alone cannot hide a write to an invalid or overflowing block. */
static unsigned char tail[128];
static char console[128];
static int written, printed, available;

const unsigned char *rawtail(void)
{
    return tail;
}

int envread(char *block, int capacity)
{
    assert(available <= capacity);
    memcpy(block, snapshot, available);
    return available;
}

void envwrite(const char *block)
{
    ++written;
    memcpy(snapshot, block, available);
}

int bdos(int function, int argument)
{
    if (function == 2) {
        assert(printed < (int)sizeof console - 1);
        console[printed++] = (char)argument;
    } else {
        assert(function == 0);
    }
    return 0;
}

void Croot(void);

static void run_command(const char *text, int capacity, const char *answer, int commits)
{
    size_t length = strlen(text);
    assert(length <= sizeof tail - 1);
    tail[0] = (unsigned char)length;
    memcpy(tail + 1, text, length);
    written = printed = 0;
    available = capacity;
    Croot();
    console[printed] = 0;
    assert(strcmp(console, answer) == 0);
    assert(written == commits);
}

int main(void)
{
    static const char initial[] = "PATH=X\0OS=CDOS\0";
    static const char added[] = "PATH=X\0OS=CDOS\0TEMP=Mixed Case path\0";
    static const char replaced[] = "PATH=X\0OS=CDOS\0TEMP=Replacement\0";
    static const char malformed[] = "\0OS=CDOS\0";

    memcpy(snapshot, initial, sizeof initial);
    expect_edit("temp", "Mixed Case path", ENV_MAX, added, sizeof added);
    memcpy(snapshot, output, sizeof snapshot);
    expect_edit("TeMp", "Replacement", ENV_MAX, replaced, sizeof replaced);
    memcpy(snapshot, output, sizeof snapshot);
    expect_edit("TeMp", "", ENV_MAX, initial, sizeof initial);
    memcpy(snapshot, output, sizeof snapshot);
    assert(env_change(snapshot, output, 16, "PATH", "long value") == -1);
    assert(memcmp(snapshot, initial, sizeof initial) == 0);
    assert(!env_matches("TEMPORARY=X", "TEMP"));

    memset(snapshot, 'x', sizeof snapshot);
    assert(env_used(snapshot, ENV_MAX) == -1);
    memcpy(snapshot, malformed, sizeof malformed);
    assert(env_change(snapshot, output, ENV_MAX, "X", "Y") == -1);
    assert(memcmp(snapshot, malformed, sizeof malformed) == 0);
    memset(snapshot, 0, sizeof snapshot);
    assert(env_used(snapshot, 1) == -1);
    assert(env_used(snapshot, ENV_MAX + 1) == -1);
    assert(env_used(snapshot, 2) == 2);
    expect_edit("A", "1234", 8, "A=1234\0", 8);
    assert(env_change(snapshot, output, 8, "A", "12345") == -1);

    memcpy(snapshot, "A=old\0AB=x\0a=other\0", sizeof "A=old\0AB=x\0a=other\0");
    expect_edit("A", "x=y", ENV_MAX, "AB=x\0A=x=y\0", sizeof "AB=x\0A=x=y\0");
    memcpy(snapshot, malformed, sizeof malformed);
    run_command("X=Y", sizeof malformed, "Invalid environment block; unchanged.\r\n", 0);
    assert(memcmp(snapshot, malformed, sizeof malformed) == 0);
    memset(snapshot, 0, sizeof snapshot);
    run_command("A=1234", 8, "", 1);
    run_command("A=12345", 8, "Insufficient environment space; unchanged.\r\n", 0);
    assert(memcmp(snapshot, "A=1234\0", 8) == 0);
    run_command("A=", 0, "SETENV requires a supported Concurrent DOS environment.\r\n", 0);
    run_command("A=", 8, "", 1);
    assert(env_used(snapshot, 8) == 2);
    return 0;
}
