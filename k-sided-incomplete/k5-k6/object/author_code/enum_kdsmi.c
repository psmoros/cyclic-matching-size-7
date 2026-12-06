/* enum_kdsmi.c : exhaustive second check for k-DSMI-CYC instances (incomplete lists, weak stability).
   Written separately from kkernel.py (shares no code).  Input format (.ksm):
     lines starting with '#' are comments; first data line "k n"; then k*n lines "t i : x1 x2 ..." where
     agent (t,i) lists agents (t+1 mod k, x1), (t+1 mod k, x2), ... best first (possibly empty list).
   A family is (a_0..a_{k-1}) with a_{t+1} on a_t's list for all t.  A matching is any set of agent-disjoint families
   (including the empty set).  Family q blocks matching M iff for all t: a_t ranks q_{t+1} strictly better than its
   M-partner (unmatched = worse than every listed agent), and q is not in M (implied: an agent cannot strictly prefer
   its own partner).  The program enumerates ALL matchings by recursion over the family list and reports how many
   are weakly stable; with -v it prints the first stable one, or for every matching one blocking family.
   Usage: enum_kdsmi FILE.ksm [-v] */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define MAXK 8
#define MAXN 8
#define MAXF 40000
static int K, N;
static int rk[MAXK][MAXN][MAXN]; /* rank (1 = best) of next-type agent x in list of (t,i); 0 = not listed */
static int fam[MAXF][MAXK]; static int nf = 0;
static int part[MAXK][MAXN];      /* index of next-type partner, -1 if unmatched */
static int used[MAXK][MAXN];
static long long nmatch = 0, nstable = 0; static int verbose = 0; static int chosen[MAXN]; static int nch = 0;

static int better(int t, int i, int x) { /* does (t,i) strictly prefer x to its partner? */
  int r = rk[t][i][x]; if (r == 0) return 0;
  int p = part[t][i]; if (p < 0) return 1;
  return r < rk[t][i][p];
}
static int find_block(void) {
  for (int f = 0; f < nf; f++) {
    int ok = 1;
    for (int t = 0; t < K && ok; t++) ok = better(t, fam[f][t], fam[f][(t + 1) % K]);
    if (ok) return f;
  }
  return -1;
}
static void rec(int start) {
  /* current partial matching is a matching: evaluate it */
  nmatch++;
  int b = find_block();
  if (b < 0) {
    nstable++;
    if (verbose && nstable == 1) {
      printf("STABLE matching:");
      for (int c = 0; c < nch; c++) { printf(" ("); for (int t = 0; t < K; t++) printf("%d%s", fam[chosen[c]][t], t < K - 1 ? "," : ""); printf(")"); }
      printf("\n");
    }
  }
  for (int f = start; f < nf; f++) {
    int ok = 1;
    for (int t = 0; t < K; t++) if (used[t][fam[f][t]]) { ok = 0; break; }
    if (!ok) continue;
    for (int t = 0; t < K; t++) { used[t][fam[f][t]] = 1; part[t][fam[f][t]] = fam[f][(t + 1) % K]; }
    chosen[nch++] = f;
    rec(f + 1);
    nch--;
    for (int t = 0; t < K; t++) { used[t][fam[f][t]] = 0; part[t][fam[f][t]] = -1; }
  }
}
int main(int argc, char **argv) {
  if (argc < 2) { fprintf(stderr, "usage\n"); return 2; }
  if (argc > 2 && !strcmp(argv[2], "-v")) verbose = 1;
  FILE *fp = fopen(argv[1], "r"); if (!fp) { perror("open"); return 2; }
  char line[4096]; int header = 0, rows = 0;
  while (fgets(line, sizeof line, fp)) {
    if (line[0] == '#' || line[0] == '\n') continue;
    if (!header) { if (sscanf(line, "%d %d", &K, &N) != 2 || K > MAXK || N > MAXN) { fprintf(stderr, "bad header\n"); return 2; } header = 1; continue; }
    int t, i; char *c = strchr(line, ':'); if (!c) { fprintf(stderr, "bad line\n"); return 2; }
    if (sscanf(line, "%d %d", &t, &i) != 2) { fprintf(stderr, "bad line\n"); return 2; }
    char *p = c + 1; int r = 0, x, off;
    while (sscanf(p, "%d%n", &x, &off) == 1) {
      if (x < 0 || x >= N || rk[t][i][x]) { fprintf(stderr, "bad entry\n"); return 2; }
      rk[t][i][x] = ++r; p += off;
    }
    rows++;
  }
  if (rows != K * N) { fprintf(stderr, "expected %d rows, got %d\n", K * N, rows); return 2; }
  /* all families: enumerate tuples, keep acceptable ones */
  int idx[MAXK]; long long tot = 1; for (int t = 0; t < K; t++) tot *= N;
  for (long long code = 0; code < tot; code++) {
    long long c = code; for (int t = 0; t < K; t++) { idx[t] = c % N; c /= N; }
    int ok = 1; for (int t = 0; t < K && ok; t++) ok = rk[t][idx[t]][idx[(t + 1) % K]] > 0;
    if (ok) { if (nf >= MAXF) { fprintf(stderr, "too many families\n"); return 2; } memcpy(fam[nf++], idx, sizeof idx); }
  }
  memset(part, -1, sizeof part);
  rec(0);
  printf("k=%d n=%d acceptable_families=%d matchings=%lld weakly_stable=%lld\n", K, N, nf, nmatch, nstable);
  return 0;
}
