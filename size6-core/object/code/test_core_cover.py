"""test_core_cover.py (lens kernel7): sampled self-test of the CORE cube cover (make_core.py) with an independent
generator. For class X (kernel-only skeleton SRC), draws random complete instances that CONTAIN the core in the sense
of the theorem (X-lists in order as the top prefix structure, plus a random set S of non-list core edges that lie in no
acceptable family of X + S, each S edge inserted at a random position above the last X-list entry or left below; all
other agents in random order below the last X-list entry), relabels free agents by the symmetry sort (kernel agent 0
of gender h-1 ranks free agents of gender h increasingly), and checks that the instance satisfies every chain of at
least one cube of CUBES. Negative control: inserting a RELEVANT non-list edge above the last X-list entry must fail
every cube.   usage: test_core_cover.py SRC CUBES.jsonl T SEED"""
import sys, json, random, itertools
src, cf, T, seed = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
rng = random.Random(seed)
rows = [l.split('#')[0].strip() for l in open(src)]
rows = [r for r in rows if r]
n = int(rows[0]); P = [[] if r == '-' else list(map(int, r.split())) for r in rows[1:]]
X = [[P[g * n + i] for i in range(3)] for g in range(3)]
cubes = [json.loads(l) for l in open(cf) if l.strip()]
base = set((g, i, x) for g in range(3) for i in range(3) for x in X[g][i])
nonlist = [(g, i, x) for g in range(3) for i in range(3) for x in range(3) if x not in X[g][i]]
def families(E):
    return set((m, w, d) for m in range(3) for w in range(3) for d in range(3)
               if (0, m, w) in E and (1, w, d) in E and (2, d, m) in E)
F0 = families(base)
def allowed(S):
    E = base | set(S)
    fam = families(E)
    # every S edge in no family of X+S
    for (g, i, x) in S:
        for (m, w, d) in fam:
            tri = {(0, m, w), (1, w, d), (2, d, m)}
            if (g, i, x) in tri:
                return False
    return True
ALLOWED = [S for r in range(len(nonlist) + 1) for S in itertools.combinations(nonlist, r) if allowed(S)]
RELEVANT = [e for e in nonlist if not allowed((e,))]
def build(S, extra_above=()):
    lists = [[None] * n for _ in range(3)]
    for g in range(3):
        for i in range(n):
            if i >= 3:
                L = list(range(n)); rng.shuffle(L); lists[g][i] = L; continue
            L = list(X[g][i])
            above = [x for (gg, ii, x) in list(S) + list(extra_above) if gg == g and ii == i and rng.random() < 0.7 or
                     (gg, ii, x) in extra_above and gg == g and ii == i]
            above = list(dict.fromkeys(above))
            for x in above:
                L.insert(rng.randrange(len(X[g][i])), x)  # before the last X-list entry
            rest = [y for y in range(n) if y not in L]
            rng.shuffle(rest)
            lists[g][i] = L + rest
    return lists
def sym_sort(lists):
    # relabel free agents of gender h so that kernel agent 0 of gender h-1 ranks them 3 < 4 < ...
    for h in range(3):
        ref = lists[(h + 2) % 3][0]
        order = [y for y in ref if y >= 3]
        mp = {y: 3 + k for k, y in enumerate(order)}
        mp.update({y: y for y in range(3)})
        # rename gender-h agents: lists of gender h-1 change entries; gender-h agents' own lists move
        lists[(h + 2) % 3] = [[mp[y] for y in L] for L in lists[(h + 2) % 3]]
        new = [None] * n
        for i in range(n):
            new[mp[i]] = lists[h][i]
        lists[h] = new
    return lists
def holds(lists, cube):
    pos = [[{y: k for k, y in enumerate(lists[g][i])} for i in range(n)] for g in range(3)]
    for g, i, ch in cube['chains']:
        for a, b in zip(ch, ch[1:]):
            if not pos[g][i][a] < pos[g][i][b]:
                return False
    return True
pos_ok = 0; pos_bad = 0; neg_ok = 0; neg_bad = 0
for t in range(T):
    S = rng.choice(ALLOWED)
    L = sym_sort(build(S))
    if any(holds(L, c) for c in cubes): pos_ok += 1
    else: pos_bad += 1
    if RELEVANT:
        e = rng.choice(RELEVANT)
        L = sym_sort(build((), extra_above=(e,)))
        if any(holds(L, c) for c in cubes): neg_bad += 1
        else: neg_ok += 1
print('TEST_CORE_COVER %s allowed_sets=%d relevant_nonlist=%d positives_covered=%d/%d negatives_rejected=%d/%d' % (
    src, len(ALLOWED), len(RELEVANT), pos_ok, pos_ok + pos_bad, neg_ok, neg_ok + neg_bad))
