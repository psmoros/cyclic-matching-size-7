/* census3x.c -- lens census3-cert, run 2026-12-01-2140 (written from scratch for this lens; no code reused).
 * Exhaustive census of REDUCED size-3 3DSMI instances (3 men, 3 women, 3 dogs, incomplete strict lists, any list may
 * be empty) with NO weakly stable matching, up to G = relabelling within genders x gender rotation (|G| = 648).
 *
 * Agents: v = 3*g + i, g = 0 men, 1 women, 2 dogs. Edge e = 9*g + 3*i + j means "agent (g,i) lists agent (g+1 mod 3, j)".
 * Family t = 9*m + 3*w + d uses edges (0,m,w), (1,w,d), (2,d,m); acceptable iff all three edges present.
 * Reduced: every present edge lies in an acceptable family.
 * Method: loop over all 2^27 edge sets; keep reduced ones; keep the canonical one (minimum 27-bit mask over its
 * G-orbit); for each canonical edge set enumerate EVERY strict ordering of every list (prod deg! orderings) and test
 * for a weakly stable matching by scanning the MAXIMAL matchings (a non-maximal matching is blocked by an acceptable
 * family of three singles, so only maximal matchings can be stable). Every unsolvable instance is put in canonical
 * form (minimum 54-bit list code over all 648 images) and deduplicated.
 * Soundness of the quotient: G maps reduced instances to reduced instances, edge sets to edge sets and preserves
 * (weak) stability of the mapped matching; every reduced instance is a G-image of an instance whose edge set is the
 * canonical representative of its edge-set orbit, and all orderings on that representative are enumerated.
 * Output: per entry count k: labelled reduced edge sets, orbits, orderings examined, unsolvable orderings, classes.
 * usage: census3x [canon FILE.cyc3]   (canon mode: print the canonical list code of a size-3 .cyc3 file)
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>

static const int P6[6][3] = {{0,1,2},{0,2,1},{1,0,2},{1,2,0},{2,0,1},{2,1,0}};
static int emap[648][27];
static int vmap[648][9];      /* vertex v -> image vertex */
static int jmap[648][3][3];   /* for source gender g: entry j (gender g+1) -> image index */
static uint32_t btab[648][4][256];
static uint32_t tri[27];

static int EI(int g, int i, int j) { return 9 * g + 3 * i + j; }

static void build(void) {
    for (int m = 0; m < 3; m++) for (int w = 0; w < 3; w++) for (int d = 0; d < 3; d++)
        tri[9*m+3*w+d] = (1u << EI(0,m,w)) | (1u << EI(1,w,d)) | (1u << EI(2,d,m));
    int k = 0;
    for (int r = 0; r < 3; r++) for (int a = 0; a < 6; a++) for (int b = 0; b < 6; b++) for (int c = 0; c < 6; c++) {
        int p[3] = {a, b, c};
        for (int g = 0; g < 3; g++) for (int i = 0; i < 3; i++) {
            vmap[k][3*g+i] = 3*((g+r)%3) + P6[p[g]][i];
            for (int j = 0; j < 3; j++) {
                emap[k][EI(g,i,j)] = EI((g+r)%3, P6[p[g]][i], P6[p[(g+1)%3]][j]);
                jmap[k][g][j] = P6[p[(g+1)%3]][j];
            }
        }
        for (int bp = 0; bp < 4; bp++) for (int v = 0; v < 256; v++) {
            uint32_t o = 0;
            for (int bit = 0; bit < 8; bit++) { int e = 8*bp + bit; if (e < 27 && (v >> bit & 1)) o |= 1u << emap[k][e]; }
            btab[k][bp][v] = o;
        }
        k++;
    }
}
static inline uint32_t gapply(int k, uint32_t m) {
    return btab[k][0][m & 255] | btab[k][1][(m >> 8) & 255] | btab[k][2][(m >> 16) & 255] | btab[k][3][(m >> 24) & 255];
}
/* lists: L[v][0..len-1], len[v] */
static uint64_t code_of(int L[9][3], int len[9]) {
    uint64_t c = 0;
    for (int v = 0; v < 9; v++) {
        uint64_t lc = 0;
        for (int x = 0; x < len[v]; x++) lc |= (uint64_t)(L[v][x] + 1) << (2*x);
        c |= lc << (6*v);
    }
    return c;
}
static uint64_t canon_code(int L[9][3], int len[9]) {
    uint64_t best = ~0ull;
    int L2[9][3], len2[9];
    for (int k = 0; k < 648; k++) {
        for (int v = 0; v < 9; v++) {
            int g = v / 3, nv = vmap[k][v];
            len2[nv] = len[v];
            for (int x = 0; x < len[v]; x++) L2[nv][x] = jmap[k][g][L[v][x]];
        }
        uint64_t c = code_of(L2, len2);
        if (c < best) best = c;
    }
    return best;
}
static int aut_count(int L[9][3], int len[9]) {
    uint64_t c0 = code_of(L, len); int cnt = 0;
    int L2[9][3], len2[9];
    for (int k = 0; k < 648; k++) {
        for (int v = 0; v < 9; v++) {
            int g = v / 3, nv = vmap[k][v];
            len2[nv] = len[v];
            for (int x = 0; x < len[v]; x++) L2[nv][x] = jmap[k][g][L[v][x]];
        }
        if (code_of(L2, len2) == c0) cnt++;
    }
    return cnt;
}
static void print_lists_of_code(FILE *f, uint64_t c) {
    for (int v = 0; v < 9; v++) {
        int lc = (int)((c >> (6*v)) & 63);
        fprintf(f, "%s[", v ? " " : "");
        int first = 1;
        for (int x = 0; x < 3; x++) { int e = (lc >> (2*x)) & 3; if (e) { fprintf(f, "%s%d", first ? "" : ",", e-1); first = 0; } }
        fprintf(f, "]");
    }
}

/* permutations of each neighbour subset of {0,1,2} */
static int nperm[8], perms[8][6][3], plen[8];
static void build_perms(void) {
    for (int s = 0; s < 8; s++) {
        int el[3], n = 0; for (int j = 0; j < 3; j++) if (s >> j & 1) el[n++] = j;
        plen[s] = n; nperm[s] = 0;
        for (int q = 0; q < 6; q++) {
            /* use P6[q] restricted to first n positions when it is a permutation of 0..n-1 */
            int ok = 1; for (int x = 0; x < n; x++) if (P6[q][x] >= n) ok = 0;
            if (!ok) continue;
            int dup = 0;
            for (int r = 0; r < nperm[s]; r++) { int same = 1; for (int x = 0; x < n; x++) if (perms[s][r][x] != el[P6[q][x]]) same = 0; if (same) dup = 1; }
            if (dup) continue;
            for (int x = 0; x < n; x++) perms[s][nperm[s]][x] = el[P6[q][x]];
            nperm[s]++;
        }
    }
}

#define MAXCLS 4096
static uint64_t cls_code[MAXCLS]; static int cls_k[MAXCLS], cls_aut[MAXCLS], ncls = 0;
static long red_lab[28], orbs[28], ords[28], unsat_ord[28], orbsize_sum[28];

/* family data for current rep */
static int nf, fm[27], fw[27], fd[27];
static int nmm, mm_n[256], mm_f[256][3], mm_partner[256][9], mm_in[256][27];

static void gen_max(int used, int start, int cur[3], int nc) {
    /* record cur if maximal: no family disjoint from used */
    int maximal = 1;
    for (int f = 0; f < nf; f++) {
        int vm = (1 << fm[f]) | (1 << (3 + fw[f])) | (1 << (6 + fd[f]));
        if (!(vm & used)) { maximal = 0; if (f >= start) { cur[nc] = f; gen_max(used | vm, f + 1, cur, nc + 1); } }
    }
    if (maximal) {
        if (nmm >= 256) { fprintf(stderr, "too many maximal matchings\n"); exit(3); }
        mm_n[nmm] = nc; for (int x = 0; x < nc; x++) mm_f[nmm][x] = cur[x];
        nmm++;
    }
}

static void setup_edges(uint32_t m) {
    nf = 0;
    for (int t = 0; t < 27; t++) if ((m & tri[t]) == tri[t]) { fm[nf] = t / 9; fw[nf] = (t / 3) % 3; fd[nf] = t % 3; nf++; }
    nmm = 0; int cur[3]; gen_max(0, 0, cur, 0);
    for (int a = 0; a < nmm; a++) {
        for (int v = 0; v < 9; v++) mm_partner[a][v] = -1;
        for (int f = 0; f < nf; f++) mm_in[a][f] = 0;
        for (int x = 0; x < mm_n[a]; x++) {
            int f = mm_f[a][x]; mm_in[a][f] = 1;
            mm_partner[a][fm[f]] = fw[f]; mm_partner[a][3 + fw[f]] = fd[f]; mm_partner[a][6 + fd[f]] = fm[f];
        }
    }
}
/* the stability test used by the census: 1 iff some maximal matching of the current edge set is not blocked */
static int solvable_rank(int rank[9][4]) {
    for (int a = 0; a < nmm; a++) {
        const int *pt = mm_partner[a];
        int blocked = 0;
        for (int f = 0; f < nf && !blocked; f++) {
            if (mm_in[a][f]) continue;
            int vm = fm[f], vw = 3 + fw[f], vd = 6 + fd[f];
            int okm = pt[vm] < 0 || rank[vm][fw[f]] < rank[vm][pt[vm]];
            int okw = pt[vw] < 0 || rank[vw][fd[f]] < rank[vw][pt[vw]];
            int okd = pt[vd] < 0 || rank[vd][fm[f]] < rank[vd][pt[vd]];
            if (okm && okw && okd) blocked = 1;
        }
        if (!blocked) return 1;
    }
    return 0;
}
static void process_rep(uint32_t m, int k) {
    setup_edges(m);
    int nb[9];
    for (int g = 0; g < 3; g++) for (int i = 0; i < 3; i++) {
        int s = 0; for (int j = 0; j < 3; j++) if (m >> EI(g,i,j) & 1) s |= 1 << j;
        nb[3*g+i] = s;
    }
    int idx[9] = {0};
    int rank[9][4];
    int L[9][3], len[9];
    for (;;) {
        for (int v = 0; v < 9; v++) {
            int s = nb[v]; len[v] = plen[s];
            rank[v][0] = rank[v][1] = rank[v][2] = 3; rank[v][3] = 3;
            for (int x = 0; x < plen[s]; x++) { L[v][x] = perms[s][idx[v]][x]; rank[v][L[v][x]] = x; }
        }
        ords[k]++;
        int solvable = solvable_rank(rank);
        if (!solvable) {
            unsat_ord[k]++;
            uint64_t c = canon_code(L, len);
            int found = 0;
            for (int q = 0; q < ncls; q++) if (cls_code[q] == c) found = 1;
            if (!found) {
                if (ncls >= MAXCLS) { fprintf(stderr, "too many classes\n"); exit(4); }
                cls_code[ncls] = c; cls_k[ncls] = k; cls_aut[ncls] = aut_count(L, len); ncls++;
            }
        }
        /* odometer */
        int v = 0;
        while (v < 9) { idx[v]++; if (idx[v] < nperm[nb[v]]) break; idx[v] = 0; v++; }
        if (v == 9) break;
    }
}

static int read_cyc3(const char *fn, int L[9][3], int len[9]) {
    FILE *f = fopen(fn, "r"); if (!f) return -1;
    char line[1024]; int row = -1;
    while (fgets(line, sizeof line, f)) {
        char *h = strchr(line, '#'); if (h) *h = 0;
        int vals[16], nv = 0; char *p = line, *e;
        for (;;) { long x = strtol(p, &e, 10); if (e == p) break; vals[nv++] = (int)x; p = e; }
        if (nv == 0) continue;
        if (row < 0) { if (nv != 1 || vals[0] != 3) { fclose(f); return -2; } row = 0; continue; }
        if (row >= 9 || nv > 3) { fclose(f); return -3; }
        len[row] = nv; for (int x = 0; x < nv; x++) L[row][x] = vals[x];
        row++;
    }
    fclose(f);
    return row == 9 ? 0 : -4;
}

int main(int argc, char **argv) {
    build(); build_perms();
    if (argc == 2 && !strcmp(argv[1], "solvefile")) {
        /* stdin: one instance per line, 9 lists separated by '|', entries by ','; prints 1 (solvable) or 0 per line */
        char line[512];
        while (fgets(line, sizeof line, stdin)) {
            int L[9][3], len[9], v = 0; char *p = line;
            for (v = 0; v < 9; v++) { len[v] = 0;
                while (*p && *p != '|' && *p != '\n') { if (*p >= '0' && *p <= '2') L[v][len[v]++] = *p - '0'; p++; }
                if (*p == '|') p++; }
            uint32_t m = 0; int rank[9][4];
            for (v = 0; v < 9; v++) { rank[v][0] = rank[v][1] = rank[v][2] = rank[v][3] = 3;
                for (int x = 0; x < len[v]; x++) { m |= 1u << (9*(v/3) + 3*(v%3) + L[v][x]); rank[v][L[v][x]] = x; } }
            setup_edges(m);
            printf("%d\n", solvable_rank(rank));
        }
        return 0;
    }
    if (argc == 3 && !strcmp(argv[1], "canon")) {
        int L[9][3], len[9];
        int rc = read_cyc3(argv[2], L, len);
        if (rc) { fprintf(stderr, "parse error %d (note: an empty list cannot be written as a blank line)\n", rc); return 2; }
        int k = 0; for (int v = 0; v < 9; v++) k += len[v];
        printf("canon %016llx entries %d aut %d lists ", (unsigned long long)canon_code(L, len), k, aut_count(L, len));
        print_lists_of_code(stdout, canon_code(L, len)); printf("\n");
        return 0;
    }
    long nred = 0, norb = 0, sumorb = 0;
    for (uint32_t m = 0; m < (1u << 27); m++) {
        uint32_t acc = 0;
        for (int t = 0; t < 27; t++) if ((m & tri[t]) == tri[t]) acc |= tri[t];
        if (acc != m) continue;
        int k = __builtin_popcount(m);
        nred++; red_lab[k]++;
        int canon = 1, stab = 0;
        for (int g = 0; g < 648; g++) { uint32_t im = gapply(g, m); if (im < m) { canon = 0; break; } if (im == m) stab++; }
        if (!canon) continue;
        if (648 % stab) { fprintf(stderr, "stabilizer %d does not divide 648\n", stab); return 5; }
        norb++; orbs[k]++; sumorb += 648 / stab; orbsize_sum[k] += 648 / stab;
        process_rep(m, k);
    }
    printf("# census3x: reduced labelled edge sets %ld, edge-set orbits %ld, sum of orbit sizes %ld (%s)\n",
           nred, norb, sumorb, sumorb == nred ? "equal, OK" : "MISMATCH");
    long tot_ord = 0, tot_uns = 0;
    printf("# k red_labelled orbits orbit_size_sum orderings_on_reps unsolvable_orderings_on_reps classes\n");
    for (int k = 0; k <= 27; k++) {
        int c = 0; for (int q = 0; q < ncls; q++) if (cls_k[q] == k) c++;
        printf("k=%d %ld %ld %ld %ld %ld %d\n", k, red_lab[k], orbs[k], orbsize_sum[k], ords[k], unsat_ord[k], c);
        tot_ord += ords[k]; tot_uns += unsat_ord[k];
    }
    printf("# total orderings examined %ld, unsolvable orderings %ld, classes %d\n", tot_ord, tot_uns, ncls);
    long lab = 0;
    for (int q = 0; q < ncls; q++) {
        printf("class %d canon %016llx entries %d aut %d labelled_copies %d lists ", q, (unsigned long long)cls_code[q],
               cls_k[q], cls_aut[q], 648 / cls_aut[q]);
        print_lists_of_code(stdout, cls_code[q]); printf("\n");
        lab += 648 / cls_aut[q];
    }
    printf("# labelled unsolvable reduced instances (orbit-stabilizer) %ld\n", lab);
    return 0;
}
