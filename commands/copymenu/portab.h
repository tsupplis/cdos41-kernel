#ifndef PORTAB_H
#define PORTAB_H
#include <stdlib.h>
#include <string.h>
typedef unsigned char UBYTE;
typedef char BYTE;
typedef int WORD, BOOLEAN;
typedef unsigned int UWORD;
typedef long LONG;
#define MIN(a,b) ((a) < (b) ? (a) : (b))
#define VOID int
#define EXTERN extern
#define MLOCAL static
#define GLOBAL
#define TRUE 1
#define FALSE 0
#define SUCCESS 0
#define FAILURE (-1)
#endif
