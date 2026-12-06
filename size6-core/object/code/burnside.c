/* burnside.c -- lens census3-cert: independent orbit count of reduced size-3 edge sets by the orbit-counting lemma.
 * Group built differently from census3x.c: as permutations sigma of the 9 agents (u -> sigma(u)) that map each gender
 * class onto a gender class cyclically (gender g -> g + r); an edge is the ordered pair (u, v) with v in gender(u)+1,
 * and sigma maps it to (sigma(u), sigma(v)). Counts: reduced labelled sets R, sum over g of |Fix(g)|, orbits =
 * that sum / |G|, and the same split by entry count. */
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>

static int eid[9][9];          /* edge id of (u,v) or -1 */
static int G[648][9], ng = 0;

int main(void) {
    int ne = 0;
    for (int u = 0; u < 9; u++) for (int v = 0; v < 9; v++) eid[u][v] = -1;
    for (int u = 0; u < 9; u++) for (int v = 0; v < 9; v++) if (v / 3 == (u / 3 + 1) % 3) eid[u][v] = ne++;
    if (ne != 27) return 1;
    /* all permutations of 9 agents that are gender-cyclic */
    int p[9];
    int perms[6][3] = {{0,1,2},{0,2,1},{1,0,2},{1,2,0},{2,0,1},{2,1,0}};
    for (int r = 0; r < 3; r++) for (int x = 0; x < 6; x++) for (int y = 0; y < 6; y++) for (int z = 0; z < 6; z++) {
        int q[3] = {x, y, z};
        for (int u = 0; u < 9; u++) p[u] = 3 * ((u / 3 + r) % 3) + perms[q[u / 3]][u % 3];
        for (int u = 0; u < 9; u++) G[ng][u] = p[u];
        ng++;
    }
    /* edge permutation tables */
    static int emp[648][27];
    for (int g = 0; g < ng; g++) for (int u = 0; u < 9; u++) for (int v = 0; v < 9; v++) if (eid[u][v] >= 0) {
        int e2 = eid[G[g][u]][G[g][v]];
        if (e2 < 0) { fprintf(stderr, "not edge preserving\n"); return 2; }
        emp[g][eid[u][v]] = e2;
    }
    /* triangles as masks */
    uint32_t tri[27]; int nt = 0;
    for (int m = 0; m < 3; m++) for (int w = 3; w < 6; w++) for (int d = 6; d < 9; d++)
        tri[nt++] = (1u << eid[m][w]) | (1u << eid[w][d]) | (1u << eid[d][m]);
    long R = 0, fixsum = 0, Rk[28] = {0}, fixk[28] = {0};
    for (uint32_t s = 0; s < (1u << 27); s++) {
        uint32_t acc = 0;
        for (int t = 0; t < 27; t++) if ((s & tri[t]) == tri[t]) acc |= tri[t];
        if (acc != s) continue;
        int k = __builtin_popcount(s);
        R++; Rk[k]++;
        for (int g = 0; g < ng; g++) {
            uint32_t im = 0;
            for (int e = 0; e < 27; e++) if (s >> e & 1) im |= 1u << emp[g][e];
            if (im == s) { fixsum++; fixk[k]++; }
        }
    }
    printf("burnside: |G| %d reduced_labelled %ld sum_fix %ld orbits %ld remainder %ld\n", ng, R, fixsum, fixsum / ng, fixsum % ng);
    for (int k = 0; k <= 27; k++) if (Rk[k]) printf("k=%d reduced_labelled %ld orbits %ld\n", k, Rk[k], fixk[k] / ng);
    return 0;
}
