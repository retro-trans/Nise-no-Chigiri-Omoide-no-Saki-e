/* CRILAYLA compressor: LZ77 over the reversed data, bits MSB first, bytes stored backwards.
   gcc -shared -O3 crilayla.c -o crilayla.dll */
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
static uint8_t *O; static int64_t N, CAP; static unsigned acc, nb;
static void put(unsigned v, int n) { while (n--) { acc = acc << 1 | (v >> n & 1); if (++nb == 8) { if (N < CAP) O[N] = acc; N++; nb = 0; acc = 0; } } }
static int lenbits(int l) { l -= 3; if (l < 3) return 2; l -= 3; if (l < 7) return 5; l -= 7; if (l < 31) return 10; l -= 31; int b = 18; while (l >= 255) { l -= 255; b += 8; } return b; }
static void putlen(int l) { l -= 3; if (l < 3) { put(l, 2); return; } put(3, 2); l -= 3; if (l < 7) { put(l, 3); return; } put(7, 3); l -= 7;
    if (l < 31) { put(l, 5); return; } put(31, 5); l -= 31; while (l >= 255) { put(255, 8); l -= 255; } put(l, 8); }
/* returns compressed size (whole CRILAYLA file) or -1; size must be > 256 */
__declspec(dllexport) int64_t encode(const uint8_t *in, int64_t size, uint8_t *out, int64_t cap) {
    int64_t n = size - 256, i, k; if (n <= 0) return -1;
    uint8_t *r = malloc(n + 8); memset(r + n, 0, 8); for (i = 0; i < n; i++) r[i] = in[size - 1 - i];
    int *head = malloc(sizeof(int) << 16), *prev = malloc(sizeof(int) * n), *bl = calloc(n + 1, 4), *bd = calloc(n + 1, 4); uint32_t *cost = malloc(4 * (n + 1));
    memset(head, -1, sizeof(int) << 16);
#define H(p) ((r[p] * 2654435u ^ r[p + 1] * 40503u ^ r[p + 2] * 257u) & 65535)
    for (i = 0; i < n; i++) {
        if (i + 2 < n) {
            unsigned h = H(i); int c = head[h], tries = 48; if (i && bl[i-1] > 200) { bl[i] = bl[i-1] - 1; bd[i] = bd[i-1]; tries = 0; }
            while (c >= 0 && i - c <= 8194 && tries--) {
                if (i - c >= 3 && r[c + bl[i]] == r[i + bl[i]]) { int l = 0; while (i + l < n && l < 4000 && r[c + l] == r[i + l]) l++; if (l > bl[i] && l >= 3) { bl[i] = l; bd[i] = i - c; if (l > 200) break; } }
                c = prev[c];
            }
            prev[i] = head[h]; head[h] = i;
        }
    }
    cost[n] = 0;
    for (i = n - 1; i >= 0; i--) {              /* optimal parse over the longest match and its prefixes */
        uint32_t best = cost[i + 1] + 9; int b = 0;
        for (k = bl[i]; k >= 3; k = k > 40 ? k - (k >> 3) : k - 1) { uint32_t c = 14 + lenbits(k) + cost[i + k]; if (c < best) { best = c; b = k; } }
        cost[i] = best; bl[i] = b;
    }
    O = malloc(size * 2 + 64); CAP = size * 2 + 64; N = 0; acc = nb = 0;
    for (i = 0; i < n;) if (bl[i]) { put(1, 1); put(bd[i] - 3, 13); putlen(bl[i]); i += bl[i]; } else { put(0, 1); put(r[i], 8); i++; }
    while (nb) put(0, 1);
    while (N & 3) O[N++] = 0;
    int64_t tot = 16 + N + 256;
    if (tot <= cap) { memcpy(out, "CRILAYLA", 8); *(uint32_t *)(out + 8) = n; *(uint32_t *)(out + 12) = N; for (i = 0; i < N; i++) out[16 + i] = O[N - 1 - i]; memcpy(out + 16 + N, in, 256); } else tot = -1;
    free(r); free(head); free(prev); free(bl); free(bd); free(cost); free(O); return tot;
}
