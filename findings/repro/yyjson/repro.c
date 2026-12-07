/* yyjson: an exact binary64 halfway value followed by enough trailing zeros
 * (> 768 significant-digit budget) is rounded up instead of to even.
 *   "1.00000000000000011102230246251565404236316680908203125" == 1 + 2^-53 exactly,
 *   i.e. halfway between 1.0 and 1.0000000000000002; ties-to-even gives 1.0.
 * Build: cc -O2 -I<yyjson>/src repro.c <yyjson>/src/yyjson.c -o repro */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include "yyjson.h"

static void run(const char *label, const char *num) {
    yyjson_doc *doc = yyjson_read(num, strlen(num), 0);
    if (!doc) { printf("%-28s parse error\n", label); return; }
    double d = yyjson_get_num(yyjson_doc_get_root(doc));
    uint64_t b; memcpy(&b, &d, 8);
    printf("%-28s len=%-5zu -> 0x%016llx (%.17g)\n", label, strlen(num), (unsigned long long)b, d);
    yyjson_doc_free(doc);
}

int main(void) {
    const char *half = "1.00000000000000011102230246251565404236316680908203125";
    char *buf = malloc(4096);
    strcpy(buf, half);                 run("halfway, no zeros", buf);
    strcpy(buf, half); strcat(buf, "0000000000"); run("halfway + 10 zeros", buf);
    strcpy(buf, half); for (int i = 0; i < 750; i++) strcat(buf, "0");
    run("halfway + 750 zeros", buf);
    printf("expected (round-half-even)   -> 0x3ff0000000000000 (1)\n");
    free(buf);
    return 0;
}
