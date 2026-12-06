/* tmc.c -- lens tm3-c (run 2026-12-02-1638): transfer-monoid decision procedure for k-DSMI-CYC (Lam-Plaxton model,
   incomplete strict lists, weak stability) with n = NN agents per type, ALL k at once.  Written from scratch in C;
   the method follows P5/attempts/k-n3/code/tm.py (credit: lens k-n3), the code shares nothing with it.

   Word w = a_0 ... a_{k-1}; letter a_t = lists of the NN agents of type t over type t+1 (type k = type 0).
   Piece of a letter: partial injection m (type t -> t+1) with every pair listed; matrix A(m)[x][y] = 1 iff y is on
   x's list and (x unmatched in m, or x ranks y strictly above m(x)).
   Summary (P,B): P = composed partial injection type 0 -> current type, B = Boolean product of the A's.
   State of a prefix = UP-SET U = {(P,B') : (P,B) a summary, B <= B'} as a bitset over NP x 2^(NN*NN).
   Ext(U,a) = upclosure{(m o P, B*A(m)) : (P,B) minimal in U, m piece of a with dom m = im P}.
   GOOD = {(P,B) : P partial identity, diag(B) = 0}.  A word has a weakly stable matching iff its state meets GOOD.
   R_{t+1} = inclusion-minimal members of {Ext(R,u) : R in R_t, u in ALPHA}; bad_k decided from R_{k-1} (closing
   letter from CLOSE) or from R_k (mode full).  Periodicity: R_j == R_i (exact, canonical text compare).

   usage: tmc MODE TMAX OUTPREFIX [--maxrank R] [--bmax B]     MODE in {full, c3k, c2}
     full : ALPHA = CLOSE = all letters; bad_k: some R in R_k misses GOOD.
     c3k  : ALPHA = letters where agent x lists x first; CLOSE = letters where agent x lists (x+1)%NN first;
            bad_k: some R in R_{k-1}, v in CLOSE with Ext(R,v) missing GOOD.
     c2   : (NN = 3) ALPHA = agent 0 lists 0 first, agent 1 lists 1 first, agent 2 any list (empty allowed);
            CLOSE = agent 0 lists 1 first, agent 1 lists 0 first, agent 2 any.
   Output: OUTPREFIX.log (progress), OUTPREFIX_R{t}.txt.gz (gzip -n of the canonical dump of R_t: one state per line, minimal
   elements "P.b" sorted; sorted lines), OUTPREFIX_bad{k}.ksm (witness instance for the first bad set at k).
*/
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <time.h>

#ifndef NN
#define NN 3
#endif
#define NB (NN * NN)
#define NM (1 << NB)
#define BW (NM >= 64 ? NM / 64 : 1)
#define MAXP 40
#define MAXL 20

static int NP;
static int NEEDFAM = 0;
static int SAFE = 0; static uint64_t *SAFEM; /* --safe: discard states containing a safe summary (method.md s5b) */
static int MAXRANK = NN, BMAX = NB, BUILD_RANK = NN; /* abstraction knobs (sound under-approximation, see method.md) */
static int PI[MAXP][NN];
static int IMG[MAXP], DOMM[MAXP], ISID[MAXP];
static int COMP[MAXP][MAXP];
static uint16_t *MUL;
static uint64_t UPM[NM][BW];
static int SW; /* words per state */
static uint64_t *GOODM;
static uint64_t SHMASK[6];

/* lists */
static int NL;
static int LST[MAXL][NN], LLEN[MAXL];
/* letters */
typedef struct { int lst[NN]; int acc; int npc[1 << NN]; int pm[1 << NN][8]; int pa[1 << NN][8]; } Letter;
static Letter *ALPHA, *CLOSE;
static int NALPHA, NCLOSE;

static int pidx(const int *p) {
  for (int i = 0; i < NP; i++) { int ok = 1; for (int x = 0; x < NN; x++) if (PI[i][x] != p[x]) { ok = 0; break; } if (ok) return i; }
  return -1;
}
static int bitof(int x, int y) { return x * NN + y; }

static void init_tables(void) {
  /* partial injections */
  int p[NN]; NP = 0;
  int tot = 1; for (int x = 0; x < NN; x++) tot *= (NN + 1);
  for (int c = 0; c < tot; c++) {
    int cc = c, used = 0, ok = 1;
    for (int x = 0; x < NN; x++) { p[x] = cc % (NN + 1) - 1; cc /= (NN + 1); if (p[x] >= 0) { if (used >> p[x] & 1) ok = 0; used |= 1 << p[x]; } }
    if (!ok) continue;
    memcpy(PI[NP], p, sizeof p); NP++;
  }
  for (int i = 0; i < NP; i++) {
    IMG[i] = DOMM[i] = 0; ISID[i] = 1;
    for (int x = 0; x < NN; x++) if (PI[i][x] >= 0) { IMG[i] |= 1 << PI[i][x]; DOMM[i] |= 1 << x; if (PI[i][x] != x) ISID[i] = 0; }
  }
  for (int i = 0; i < NP; i++) for (int j = 0; j < NP; j++) {
    int q[NN];
    for (int x = 0; x < NN; x++) q[x] = (PI[i][x] >= 0) ? PI[j][PI[i][x]] : -1;
    COMP[i][j] = pidx(q);
  }
  MUL = malloc(sizeof(uint16_t) * NM * NM);
  for (int b = 0; b < NM; b++) for (int a = 0; a < NM; a++) {
    int c = 0;
    for (int x = 0; x < NN; x++) for (int y = 0; y < NN; y++) if (b >> bitof(x, y) & 1)
      for (int z = 0; z < NN; z++) if (a >> bitof(y, z) & 1) c |= 1 << bitof(x, z);
    MUL[b * NM + a] = (uint16_t)c;
  }
  memset(UPM, 0, sizeof UPM);
  for (int b = 0; b < NM; b++) for (int c = 0; c < NM; c++) if ((b & c) == b) UPM[b][c >> 6] |= 1ULL << (c & 63);
  SW = (NP + 1) * BW; /* extra block NP: up-set of the acceptability matrix Reach (only with --needfam) */
  GOODM = calloc(SW, 8);
  int idm = 0; for (int x = 0; x < NN; x++) idm |= 1 << bitof(x, x);
  for (int i = 0; i < NP; i++) if (ISID[i]) for (int b = 0; b < NM; b++) if (!(b & idm)) GOODM[i * BW + (b >> 6)] |= 1ULL << (b & 63);
  for (int i = 0; i < 6; i++) { SHMASK[i] = 0; for (int j = 0; j < 64; j++) if (j >> i & 1) SHMASK[i] |= 1ULL << j; }
  /* lists: ordered subsets */
  NL = 0;
  for (int len = 0; len <= NN; len++) {
    int idx[NN];
    /* enumerate all sequences of distinct elements of length len */
    int total = 1; for (int i = 0; i < len; i++) total *= NN;
    for (int c = 0; c < total; c++) {
      int cc = c, used = 0, ok = 1;
      for (int i = 0; i < len; i++) { idx[i] = cc % NN; cc /= NN; if (used >> idx[i] & 1) ok = 0; used |= 1 << idx[i]; }
      if (!ok) continue;
      LLEN[NL] = len; for (int i = 0; i < len; i++) LST[NL][i] = idx[i]; NL++;
    }
  }
}

static void build_letter(Letter *L, const int *lst) {
  memcpy(L->lst, lst, sizeof(int) * NN);
  memset(L->npc, 0, sizeof L->npc);
  L->acc = 0; for (int x = 0; x < NN; x++) for (int r = 0; r < LLEN[lst[x]]; r++) L->acc |= 1 << bitof(x, LST[lst[x]][r]);
  for (int j = 0; j < NP; j++) {
    int ok = 1, A = 0;
    for (int x = 0; x < NN && ok; x++) {
      int l = lst[x];
      if (PI[j][x] < 0) { for (int r = 0; r < LLEN[l]; r++) A |= 1 << bitof(x, LST[l][r]); }
      else {
        int r; for (r = 0; r < LLEN[l]; r++) if (LST[l][r] == PI[j][x]) break;
        if (r == LLEN[l] || r + 1 > BUILD_RANK) ok = 0; else for (int s = 0; s < r; s++) A |= 1 << bitof(x, LST[l][s]);
      }
    }
    if (!ok) continue;
    int d = DOMM[j];
    L->pm[d][L->npc[d]] = j; L->pa[d][L->npc[d]] = A; L->npc[d]++;
  }
}

static int list_first(int l) { return LLEN[l] ? LST[l][0] : -1; }

static int letter_ok(const char *mode, int closing, const int *lst) {
  if (!strcmp(mode, "full")) return 1;
  if (!strcmp(mode, "c3k")) {
    for (int x = 0; x < NN; x++) { int want = closing ? (x + 1) % NN : x; if (list_first(lst[x]) != want) return 0; }
    return 1;
  }
  if (!strcmp(mode, "c2a") || !strcmp(mode, "c2b")) {
    if (NN != 3) return 0;
    int w0 = closing ? 1 : 0, w1 = closing ? 0 : 1;
    if (list_first(lst[0]) != w0 || list_first(lst[1]) != w1) return 0;
    if (!strcmp(mode, "c2a")) return closing ? (LLEN[lst[2]] == 0) : 1;          /* closing agent 2 inactive */
    if (closing) return LLEN[lst[2]] > 0 && list_first(lst[2]) != 2;             /* c2b: closing agent 2 top in {0,1} */
    return LLEN[lst[2]] > 0;                                                      /* c2b: every agent 2 active */
  }
  if (!strcmp(mode, "c2")) {
    if (NN != 3) return 0;
    int w0 = closing ? 1 : 0, w1 = closing ? 0 : 1;
    return list_first(lst[0]) == w0 && list_first(lst[1]) == w1;
  }
  return 0;
}

static Letter *make_alpha(const char *mode, int closing, int *cnt) {
  int tot = 1; for (int x = 0; x < NN; x++) tot *= NL;
  Letter *A = malloc(sizeof(Letter) * tot); int n = 0;
  for (int c = 0; c < tot; c++) {
    int lst[NN], cc = c; for (int x = 0; x < NN; x++) { lst[x] = cc % NL; cc /= NL; }
    if (!letter_ok(mode, closing, lst)) continue;
    build_letter(&A[n++], lst);
  }
  *cnt = n; return A;
}

/* ---------- states ---------- */
static int popc_state(const uint64_t *s) { int c = 0; for (int i = 0; i < SW; i++) c += __builtin_popcountll(s[i]); return c; }

/* minimal elements of block (BW words) -> out mask */
static void block_min(const uint64_t *w, uint64_t *mn) {
  uint64_t nm[BW]; memset(nm, 0, sizeof nm);
  for (int i = 0; i < NB; i++) {
    if (i < 6) {
      int sh = 1 << i;
      for (int j = 0; j < BW; j++) nm[j] |= (w[j] << sh) & SHMASK[i];
    } else {
      int ws = 1 << (i - 6);
      for (int j = 0; j < BW; j++) if (j & ws) nm[j] |= w[j ^ ws];
    }
  }
  for (int j = 0; j < BW; j++) mn[j] = w[j] & ~nm[j];
  if (NM < 64) mn[0] &= (NM == 64 ? ~0ULL : ((1ULL << NM) - 1));
}

static void ext_b(const uint64_t *s, const Letter *L, uint64_t *out, int bmax) {
  memset(out, 0, 8 * SW);
  for (int p = 0; p < NP; p++) {
    const uint64_t *w = s + p * BW;
    int any = 0; for (int j = 0; j < BW; j++) if (w[j]) { any = 1; break; }
    if (!any) continue;
    int d = IMG[p]; int np = L->npc[d]; if (!np) continue;
    uint64_t mn[BW]; block_min(w, mn);
    for (int j = 0; j < BW; j++) {
      uint64_t x = mn[j];
      while (x) {
        int b = j * 64 + __builtin_ctzll(x); x &= x - 1;
        for (int q = 0; q < np; q++) {
          int p2 = COMP[p][L->pm[d][q]]; int b2 = MUL[b * NM + L->pa[d][q]];
          if (__builtin_popcount(b2) > bmax) continue;
          uint64_t *o = out + p2 * BW; const uint64_t *u = UPM[b2];
          for (int t = 0; t < BW; t++) o[t] |= u[t];
        }
      }
    }
  }
}

static int first_bit_block(const uint64_t *w) { for (int j = 0; j < BW; j++) if (w[j]) return j * 64 + __builtin_ctzll(w[j]); return -1; }
static void reach_update(const uint64_t *s, const Letter *L, uint64_t *out) {
  if (!NEEDFAM) return;
  int R = first_bit_block(s + NP * BW); if (R < 0) return;
  int R2 = MUL[R * NM + L->acc];
  memcpy(out + NP * BW, UPM[R2], 8 * BW);
}
static int reach_trace_nonzero(const uint64_t *s) {
  if (!NEEDFAM) return 1;
  int idm = 0; for (int x = 0; x < NN; x++) idm |= 1 << bitof(x, x);
  int R = first_bit_block(s + NP * BW); return R >= 0 && (R & idm);
}
static void ext(const uint64_t *s, const Letter *L, uint64_t *out) { ext_b(s, L, out, BMAX); reach_update(s, L, out); }
static void ext_exact(const uint64_t *s, const Letter *L, uint64_t *out) { ext_b(s, L, out, NB); reach_update(s, L, out); }
static void init_safe(const char *mode) {
  SAFEM = calloc(SW, 8);
  for (int p = 0; p < NP; p++) {
    int ok = 1;
    for (int x = 0; x < NN; x++) if (PI[p][x] >= 0) {
      if (!strcmp(mode, "c3k")) { if ((PI[p][x] + 1) % NN != x) ok = 0; }          /* rot o P = id on dom P */
      else if (!strcmp(mode, "c2") || !strcmp(mode, "c2a") || !strcmp(mode, "c2b")) { if (x > 1 || PI[p][x] > 1 || PI[p][x] != 1 - x) ok = 0; } /* swap o P = id, inside {0,1} */
      else ok = 0;
    }
    if (!ok) continue;
    int im = IMG[p];
    for (int b = 0; b < NM; b++) {
      int good = 1;
      for (int x = 0; x < NN; x++) for (int y = 0; y < NN; y++) if ((b >> bitof(x, y) & 1) && !(im >> y & 1)) good = 0;
      if (!strcmp(mode, "c2a") && IMG[p] == 3) good = 1;  /* c2a: full swap chain; walks die at tops or at the empty closing agent 2 */
      if (good) SAFEM[p * BW + (b >> 6)] |= 1ULL << (b & 63);
    }
  }
}
/* --gsafe: SAFEM = greatest fixed point S of: (p,b) in S iff every closing letter has a piece giving a GOOD summary
   and every letter of ALPHA has a piece (dom = im p) whose image is in S.  (method.md s5b, PROVED-HERE there.) */
static int GSAFE = 0, SAFE1 = 0;
static int ACCT = -1; static const char *RESUME = NULL; static int RESUMET = 0; /* --accum T, --resume FILE.gz T */
static void init_gamesafe(const Letter *AL, int nal, const Letter *CL, int ncl, FILE *log) {
  int idm = 0; for (int x = 0; x < NN; x++) idm |= 1 << bitof(x, x);
  uint8_t *S = malloc(NP * NM), *CO = malloc(NP * NM);
  for (int p = 0; p < NP; p++) for (int b = 0; b < NM; b++) {
    int ok = 1;
    for (int v = 0; v < ncl && ok; v++) {
      const Letter *L = &CL[v]; int d = IMG[p], f = 0;
      for (int q = 0; q < L->npc[d]; q++) { int p2 = COMP[p][L->pm[d][q]]; int b2 = MUL[b * NM + L->pa[d][q]]; if (ISID[p2] && !(b2 & idm)) { f = 1; break; } }
      if (!f) ok = 0;
    }
    CO[p * NM + b] = ok; S[p * NM + b] = ok;
  }
  int rounds = 0, changed = 1;
  while (changed) {
    changed = 0; rounds++;
    for (int p = 0; p < NP; p++) for (int b = 0; b < NM; b++) {
      if (!S[p * NM + b]) continue;
      int ok = 1;
      for (int a = 0; a < nal && ok; a++) {
        const Letter *L = &AL[a]; int d = IMG[p], f = 0;
        for (int q = 0; q < L->npc[d]; q++) { int p2 = COMP[p][L->pm[d][q]]; int b2 = MUL[b * NM + L->pa[d][q]]; if (S[p2 * NM + b2]) { f = 1; break; } }
        if (!f) ok = 0;
      }
      if (!ok) { S[p * NM + b] = 0; changed = 1; }
    }
  }
  memset(SAFEM, 0, 8 * SW); long cnt = 0, cco = 0;
  for (int p = 0; p < NP; p++) for (int b = 0; b < NM; b++) { if (CO[p * NM + b]) cco++; if (S[p * NM + b]) { cnt++; SAFEM[p * BW + (b >> 6)] |= 1ULL << (b & 63); } }
  fprintf(log, "gsafe: closing-good summaries=%ld, game-safe summaries=%ld, rounds=%d\n", cco, cnt, rounds);
  free(S); free(CO);
}
static int is_safe(const uint64_t *s) { if (!SAFE) return 0; for (int i = 0; i < SW; i++) if (s[i] & SAFEM[i]) return 1; return 0; }
static int meets_good(const uint64_t *s) { for (int i = 0; i < SW; i++) if (s[i] & GOODM[i]) return 1; return 0; }
static int subset(const uint64_t *a, const uint64_t *b) { for (int i = 0; i < SW; i++) if (a[i] & ~b[i]) return 0; return 1; }

static uint64_t hash_state(const uint64_t *s) {
  uint64_t h = 1469598103934665603ULL;
  for (int i = 0; i < SW; i++) { h ^= s[i]; h *= 1099511628211ULL; h ^= h >> 29; }
  return h;
}

/* signature: per P, bits for membership of test elements (monotone under inclusion) */
#define SIGW 4
static int TEST[3];
static void signature(const uint64_t *s, uint64_t *sig) {
  memset(sig, 0, 8 * SIGW);
  int bi = 0;
  for (int p = 0; p < NP; p++) for (int t = 0; t < 3; t++, bi++) {
    int b = TEST[t];
    if (s[p * BW + (b >> 6)] >> (b & 63) & 1) sig[bi >> 6] |= 1ULL << (bi & 63);
  }
}

/* ---------- generation storage ---------- */
typedef struct {
  int n, cap;
  uint64_t *st;      /* n * SW */
  uint64_t *sig;     /* n * SIGW */
  int *pop;
  int *par, *let;    /* witness: parent index in previous generation, letter index in ALPHA */
  int *alive;
} Gen;

static void gen_init(Gen *g, int cap) {
  g->n = 0; g->cap = cap;
  g->st = malloc(8ULL * SW * cap); g->sig = malloc(8ULL * SIGW * cap); g->pop = malloc(sizeof(int) * cap);
  g->par = malloc(sizeof(int) * cap); g->let = malloc(sizeof(int) * cap); g->alive = malloc(sizeof(int) * cap);
  if (!g->st || !g->sig) { fprintf(stderr, "alloc fail\n"); exit(2); }
}
static void gen_free(Gen *g) { free(g->st); free(g->sig); free(g->pop); free(g->par); free(g->let); free(g->alive); }
static void gen_push(Gen *g, const uint64_t *s, int par, int let) {
  if (g->n == g->cap) {
    g->cap *= 2;
    g->st = realloc(g->st, 8ULL * SW * g->cap); g->sig = realloc(g->sig, 8ULL * SIGW * g->cap);
    g->pop = realloc(g->pop, sizeof(int) * g->cap); g->par = realloc(g->par, sizeof(int) * g->cap);
    g->let = realloc(g->let, sizeof(int) * g->cap); g->alive = realloc(g->alive, sizeof(int) * g->cap);
    if (!g->st || !g->sig) { fprintf(stderr, "alloc fail\n"); exit(2); }
  }
  int i = g->n++;
  memcpy(g->st + (size_t)i * SW, s, 8 * SW);
  signature(s, g->sig + (size_t)i * SIGW);
  g->pop[i] = popc_state(s); g->par[i] = par; g->let[i] = let; g->alive[i] = 1;
}

/* hash table over alive states of the new generation (exact dedupe) */
static int *HT; static size_t HTCAP;
static void ht_reset(size_t cap) { free(HT); HTCAP = cap; HT = malloc(sizeof(int) * cap); for (size_t i = 0; i < cap; i++) HT[i] = -1; }

/* witness history */
typedef struct { int n; int *par; int *let; } Hist;
static Hist *HIST; static int NHIST;

static FILE *LOG;
static double T0;
static double now(void) { struct timespec ts; clock_gettime(CLOCK_MONOTONIC, &ts); return ts.tv_sec + ts.tv_nsec * 1e-9; }

/* canonical text of a generation */
static int cmp_lines(const void *a, const void *b) { return strcmp(*(char *const *)a, *(char *const *)b); }
static char *canon_text(Gen *g, size_t *len) {
  char **lines = malloc(sizeof(char *) * (g->n + 1));
  int nl = 0;
  for (int i = 0; i < g->n; i++) {
    if (!g->alive[i]) continue;
    const uint64_t *s = g->st + (size_t)i * SW;
    char buf[65536]; int bl = 0;
    for (int p = 0; p < NP + 1; p++) {
      uint64_t mn[BW]; block_min(s + p * BW, mn);
      for (int j = 0; j < BW; j++) { uint64_t x = mn[j]; while (x) { int b = j * 64 + __builtin_ctzll(x); x &= x - 1; bl += sprintf(buf + bl, "%s%d.%d", bl ? " " : "", p, b); } }
    }
    buf[bl] = 0; lines[nl++] = strdup(buf);
  }
  qsort(lines, nl, sizeof(char *), cmp_lines);
  size_t tot = 0; for (int i = 0; i < nl; i++) tot += strlen(lines[i]) + 1;
  char *out = malloc(tot + 1); size_t o = 0;
  for (int i = 0; i < nl; i++) { size_t l = strlen(lines[i]); memcpy(out + o, lines[i], l); out[o + l] = '\n'; o += l + 1; free(lines[i]); }
  out[o] = 0; free(lines); *len = o; return out;
}

static void write_ksm(const char *path, int k, int *word_letters, const Letter *closeL, const char *mode) {
  FILE *f = fopen(path, "w");
  fprintf(f, "# witness from tmc.c mode=%s k=%d n=%d\n%d %d\n", mode, k, NN, k, NN);
  for (int t = 0; t < k; t++) {
    const Letter *L = (t == k - 1 && closeL) ? closeL : &ALPHA[word_letters[t]];
    for (int x = 0; x < NN; x++) {
      fprintf(f, "%d %d :", t, x);
      int l = L->lst[x]; for (int r = 0; r < LLEN[l]; r++) fprintf(f, " %d", LST[l][r]);
      fprintf(f, "\n");
    }
  }
  fclose(f);
}

/* trace witness word of state i of generation t (letters a_0..a_{t-1}) */
static void trace_word(int t, int i, int *word) {
  for (int s = t; s >= 1; s--) { word[s - 1] = HIST[s].let[i]; i = HIST[s].par[i]; }
}

int main(int argc, char **argv) {
  if (argc < 4) { fprintf(stderr, "usage: tmc MODE TMAX OUTPREFIX\n"); return 1; }
  const char *mode = argv[1]; int TMAX = atoi(argv[2]); const char *pre = argv[3];
  char path[1024];
  snprintf(path, sizeof path, "%s.log", pre); LOG = fopen(path, "w");
  T0 = now();
  init_tables();
  int idm = 0; for (int x = 0; x < NN; x++) idm |= 1 << bitof(x, x);
  TEST[0] = NM - 1; TEST[1] = (NM - 1) & ~idm; TEST[2] = (NN == 3) ? 0x3F : 0x3;
  int full = !strcmp(mode, "full");
  for (int a = 4; a < argc; a++) { if (!strcmp(argv[a], "--maxrank")) MAXRANK = atoi(argv[++a]); else if (!strcmp(argv[a], "--bmax")) BMAX = atoi(argv[++a]); else if (!strcmp(argv[a], "--needfam")) NEEDFAM = 1; else if (!strcmp(argv[a], "--safe")) SAFE = 1; else if (!strcmp(argv[a], "--gsafe")) { SAFE = 1; GSAFE = 1; } else if (!strcmp(argv[a], "--safe1")) { SAFE = 1; SAFE1 = 1; } else if (!strcmp(argv[a], "--accum")) ACCT = atoi(argv[++a]); else if (!strcmp(argv[a], "--resume")) { RESUME = argv[++a]; RESUMET = atoi(argv[++a]); } }
  init_safe(mode);
  BUILD_RANK = MAXRANK; ALPHA = make_alpha(mode, 0, &NALPHA);
  BUILD_RANK = NN; CLOSE = full ? NULL : make_alpha(mode, 1, &NCLOSE);
  if (GSAFE && !full) init_gamesafe(ALPHA, NALPHA, CLOSE, NCLOSE, LOG);
  fprintf(LOG, "safe1=%d (1: kept states whose every one-letter extension is safe and every closing is good are removed)\n", SAFE1);
  fprintf(LOG, "safe=%d (1: states containing a safe summary are discarded)\n", SAFE);
  fprintf(LOG, "needfam=%d (1: only words with an acceptable family are tested; state block %d = up-set of Reach)\n", NEEDFAM, NP);
  fprintf(LOG, "maxrank=%d bmax=%d (exact iff maxrank=%d and bmax=%d; closing step always exact)\n", MAXRANK, BMAX, NN, NB);
  fprintf(LOG, "tmc NN=%d mode=%s NP=%d NM=%d state_words=%d lists=%d alpha=%d close=%d\n", NN, mode, NP, NM, SW, NL, NALPHA, full ? NALPHA : NCLOSE);
  fflush(LOG);
  /* R_0 */
  Gen cur; gen_init(&cur, 1024);
  {
    uint64_t *s0 = calloc(SW, 8);
    for (int D = 0; D < (1 << NN); D++) {
      int p[NN]; for (int x = 0; x < NN; x++) p[x] = (D >> x & 1) ? x : -1;
      int pi = pidx(p);
      for (int t = 0; t < BW; t++) s0[pi * BW + t] |= UPM[idm][t];
    }
    if (NEEDFAM) memcpy(s0 + NP * BW, UPM[idm], 8 * BW);
    if (!RESUME) gen_push(&cur, s0, -1, -1);
    free(s0);
  }
  if (RESUME) {   /* load R_RESUMET from a canonical dump (gzip); witnesses are not available after a resume */
    char cmd[1200]; snprintf(cmd, sizeof cmd, "gzip -dc '%s'", RESUME);
    FILE *g = popen(cmd, "r"); if (!g) { fprintf(LOG, "resume popen fail\n"); return 3; }
    static char line[1 << 17]; uint64_t *st = malloc(8 * SW);
    while (fgets(line, sizeof line, g)) {
      memset(st, 0, 8 * SW); char *c = line;
      while (*c && *c != '\n') { int pp = strtol(c, &c, 10); c++; int bb = strtol(c, &c, 10); while (*c == ' ') c++;
        for (int w = 0; w < BW; w++) st[pp * BW + w] |= UPM[bb][w]; }
      gen_push(&cur, st, -1, -1);
    }
    pclose(g); free(st);
    fprintf(LOG, "resumed from %s as R_%d: %d states\n", RESUME, RESUMET, cur.n);
  }
  if (ACCT >= 0) fprintf(LOG, "accum from t=%d: R_{t+1} = Min(R_t together with Ext(R_t, ALPHA)) (method.md s5d)\n", ACCT);
  HIST = calloc(TMAX + 2, sizeof(Hist)); NHIST = 0;
  HIST[0].n = 1; HIST[0].par = calloc(1, sizeof(int)); HIST[0].let = calloc(1, sizeof(int));
  uint64_t *hashes = calloc(TMAX + 2, 8); size_t *lens = calloc(TMAX + 2, sizeof(size_t));
  uint64_t *tmp = malloc(8 * SW); uint64_t sigx[SIGW];
  int period_found = 0;
  for (int t = RESUME ? RESUMET : 0; t <= TMAX; t++) {
    /* canonical dump of R_t */
    size_t len; char *txt = canon_text(&cur, &len);
    uint64_t h = 1469598103934665603ULL; for (size_t i = 0; i < len; i++) { h ^= (unsigned char)txt[i]; h *= 1099511628211ULL; }
    hashes[t] = h; lens[t] = len;
    { char cmd[1200]; snprintf(cmd, sizeof cmd, "gzip -n > '%s_R%d.txt.gz'", pre, t);
      FILE *f = popen(cmd, "w"); if (!f) { fprintf(LOG, "popen fail\n"); exit(3); } fwrite(txt, 1, len, f); pclose(f); }
    /* bad test */
    int alive = 0, maxmin = 0; for (int i = 0; i < cur.n; i++) if (cur.alive[i]) alive++;
    long nbad = 0; int witi = -1, witv = -1; int kk = full ? t : t + 1;
    for (int i = 0; i < cur.n; i++) {
      if (!cur.alive[i]) continue;
      const uint64_t *s = cur.st + (size_t)i * SW;
      if (full) { if (t >= 1 && !meets_good(s) && reach_trace_nonzero(s)) { nbad++; if (witi < 0) witi = i; } }
      else {
        for (int v = 0; v < NCLOSE; v++) { ext_exact(s, &CLOSE[v], tmp); if (!meets_good(tmp) && reach_trace_nonzero(tmp)) { nbad++; if (witi < 0) { witi = i; witv = v; } } }
      }
    }
    fprintf(LOG, "t=%d R_t=%d dump_bytes=%zu k=%d bad=%ld t_s=%.1f\n", t, alive, len, kk, nbad, now() - T0);
    if (witi >= 0 && (RESUME || ACCT >= 0)) { fprintf(LOG, "  BAD (no witness in resume/accum mode)\n"); }
    else if (witi >= 0) {
      int *word = calloc(t + 2, sizeof(int)); trace_word(t, witi, word);
      snprintf(path, sizeof path, "%s_bad_k%d.ksm", pre, kk);
      write_ksm(path, kk, word, full ? NULL : &CLOSE[witv], mode);
      fprintf(LOG, "  BAD_WITNESS k=%d file=%s\n", kk, path);
      free(word);
    }
    fflush(LOG);
    /* periodicity */
    for (int s = 0; s < t; s++) if (hashes[s] == h && lens[s] == len) {
      char cmd[1200]; snprintf(cmd, sizeof cmd, "gzip -dc '%s_R%d.txt.gz'", pre, s);
      FILE *g = popen(cmd, "r"); char *old = malloc(len + 2); size_t rd = g ? fread(old, 1, len + 1, g) : 0; if (g) pclose(g);
      if (rd == len && !memcmp(old, txt, len)) {
        fprintf(LOG, "PERIODIC: R_%d == R_%d (exact text compare); period %d from t=%d\n", t, s, t - s, s);
        period_found = 1;
      }
      free(old);
      if (period_found) break;
    }
    free(txt);
    if (period_found || t == TMAX) break;
    /* next generation */
    Gen nxt; gen_init(&nxt, 4096); ht_reset(1 << 20); size_t htn = 0;
    long ncand = 0, ndup = 0, ndom = 0, nrem = 0, nsafe = 0;
    int mru = -1;
    for (int i = 0; i < cur.n; i++) {
      if (!cur.alive[i]) continue;
      const uint64_t *s = cur.st + (size_t)i * SW;
      for (int a = (ACCT >= 0 && t >= ACCT) ? -1 : 0; a < NALPHA; a++) {
        if (a < 0) memcpy(tmp, s, 8 * SW); else ext(s, &ALPHA[a], tmp);
        ncand++;
        if (is_safe(tmp)) { nsafe++; continue; }
        uint64_t hh = hash_state(tmp);
        size_t pos = hh & (HTCAP - 1); int dup = 0;
        while (HT[pos] >= 0) { if (!memcmp(nxt.st + (size_t)HT[pos] * SW, tmp, 8 * SW)) { dup = 1; break; } pos = (pos + 1) & (HTCAP - 1); }
        if (dup) { ndup++; continue; }   /* identical state already seen (alive, or dominated-removed: either way covered) */
        signature(tmp, sigx); int pc = popc_state(tmp);
        int dominated = 0;
        if (mru >= 0 && nxt.alive[mru] && nxt.pop[mru] <= pc && subset(nxt.st + (size_t)mru * SW, tmp)) dominated = 1;
        for (int j = 0; j < nxt.n && !dominated; j++) {
          if (!nxt.alive[j] || nxt.pop[j] > pc) continue;
          const uint64_t *sg = nxt.sig + (size_t)j * SIGW; int ok = 1;
          for (int w = 0; w < SIGW; w++) if (sg[w] & ~sigx[w]) { ok = 0; break; }
          if (!ok) continue;
          if (subset(nxt.st + (size_t)j * SW, tmp)) { dominated = 1; mru = j; }
        }
        /* record in hash table even if dominated (it is covered by an alive-or-removed-but-covered state) */
        if (dominated) { ndom++; continue; }
        /* remove alive supersets */
        for (int j = 0; j < nxt.n; j++) {
          if (!nxt.alive[j] || nxt.pop[j] < pc) continue;
          const uint64_t *sg = nxt.sig + (size_t)j * SIGW; int ok = 1;
          for (int w = 0; w < SIGW; w++) if (sigx[w] & ~sg[w]) { ok = 0; break; }
          if (!ok) continue;
          if (subset(tmp, nxt.st + (size_t)j * SW)) { nxt.alive[j] = 0; nrem++; }
        }
        gen_push(&nxt, tmp, i, a);
        if (htn * 2 > HTCAP) { /* rehash */
          size_t nc = HTCAP * 2; free(HT); HTCAP = nc; HT = malloc(sizeof(int) * nc); for (size_t q = 0; q < nc; q++) HT[q] = -1;
          for (int j = 0; j < nxt.n; j++) { size_t ps = hash_state(nxt.st + (size_t)j * SW) & (HTCAP - 1); while (HT[ps] >= 0) ps = (ps + 1) & (HTCAP - 1); HT[ps] = j; }
        } else { HT[pos] = nxt.n - 1; }
        htn++;
      }
      if ((i & 1023) == 1023) { fprintf(LOG, "  progress t=%d i=%d/%d nxt=%d cand=%ld t_s=%.1f\n", t, i + 1, cur.n, nxt.n, ncand, now() - T0); fflush(LOG); }
    }
    /* compact: keep alive; remap witness parents */
    Gen cmp; gen_init(&cmp, nxt.n + 1);
    long nsafe1 = 0;
    for (int j = 0; j < nxt.n; j++) if (nxt.alive[j]) {
      const uint64_t *sj = nxt.st + (size_t)j * SW;
      if (SAFE1 && !full) { /* one-letter lookahead: every letter leads to a safe state, every closing letter is good */
        int s1 = 1;
        for (int a = 0; a < NALPHA && s1; a++) { ext(sj, &ALPHA[a], tmp); if (!is_safe(tmp)) s1 = 0; }
        for (int v = 0; v < NCLOSE && s1; v++) { ext_exact(sj, &CLOSE[v], tmp); if (!meets_good(tmp)) s1 = 0; }
        if (s1) { nsafe1++; continue; }
      }
      gen_push(&cmp, sj, nxt.par[j], nxt.let[j]);
    }
    if (SAFE1) { fprintf(LOG, "  safe1_removed=%ld\n", nsafe1); }
    fprintf(LOG, "  gen t+1=%d safe_discarded=%ld cand=%ld dup=%ld dominated=%ld removed=%ld kept=%d t_s=%.1f\n", t + 1, nsafe, ncand, ndup, ndom, nrem, cmp.n, now() - T0);
    fflush(LOG);
    /* parents refer to indices in cur (which is compacted already) */
    HIST[t + 1].n = cmp.n; HIST[t + 1].par = malloc(sizeof(int) * (cmp.n + 1)); HIST[t + 1].let = malloc(sizeof(int) * (cmp.n + 1));
    for (int j = 0; j < cmp.n; j++) { HIST[t + 1].par[j] = cmp.par[j]; HIST[t + 1].let[j] = cmp.let[j]; }
    gen_free(&nxt); gen_free(&cur); cur = cmp;
  }
  fprintf(LOG, "%s t_s=%.1f\n", period_found ? "DONE_PERIODIC" : "DONE_TMAX_NO_PERIOD", now() - T0);
  fclose(LOG);
  return 0;
}
