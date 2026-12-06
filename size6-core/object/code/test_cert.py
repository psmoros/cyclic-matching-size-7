"""test_cert.py (lens kernel7): validates cert.py's encoding against a direct blocking scan.
For T random strict completions of the skeleton and R random perfect matchings each:
  (1) the completion's pair-variable assignment satisfies every transitivity clause;
  (2) the cut clause of mu (aux set to the value of its conjunction) is true  <=>  some triple blocks mu (direct scan);
  R = -1: all n!^2 matchings (use on small skeletons).
usage: test_cert.py SKEL T R SEED"""
import sys, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cert

skel, T, R, seed = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
rng = random.Random(seed)
n, pre = cert.parse_skel(skel)
bad = 0; checks = 0; blocked_cnt = 0
for t in range(T):
    lists = []
    for g in range(3):
        lg = []
        for i in range(n):
            tail = [a for a in range(n) if a not in pre[g][i]]
            rng.shuffle(tail)
            lg.append(list(pre[g][i]) + tail)
        lists.append(lg)
    rank = [[{a: k for k, a in enumerate(lists[g][i])} for i in range(n)] for g in range(3)]
    E = cert.Enc(n, pre)
    val = {}
    for (g, i, a, b), v in E.var.items():
        val[v] = rank[g][i][a] < rank[g][i][b]
    ev = lambda l: val[l] if l > 0 else not val[-l]
    base = list(E.cls)
    for c in base:
        if not any(ev(l) for l in c):
            bad += 1
    import itertools
    pairs = ([(list(a), list(b)) for a in itertools.permutations(range(n)) for b in itertools.permutations(range(n))] if R < 0
             else [(rng.sample(range(n), n), rng.sample(range(n), n)) for _ in range(R)])
    for sig, tau in pairs:
        k0 = len(E.cls)
        res = E.cut(sig, tau)
        newc = E.cls[k0:]
        # aux values
        auxval = {}
        for key, a in E.auxmap.items():
            auxval[a] = all(ev(l) for l in key)
        def ev2(l):
            v = abs(l)
            x = auxval[v] if v in auxval else val[v]
            return x if l > 0 else not x
        if res == 'trivial':
            cutval = True
        else:
            cutval = any(ev2(l) for l in newc[-1])
        dog = [tau[sig[m]] for m in range(n)]
        mand = {dog[m]: m for m in range(n)}
        blocked = any(rank[0][m][w] < rank[0][m][sig[m]] and rank[1][w][d] < rank[1][w][tau[w]] and rank[2][d][m] < rank[2][d][mand[d]]
                      for m in range(n) for w in range(n) for d in range(n))
        blocked_cnt += blocked
        checks += 1
        if blocked != cutval:
            bad += 1
print('TEST_CERT skel=%s completions=%d matchings_checked=%d blocked=%d mismatches=%d' % (skel, T, checks, blocked_cnt, bad))
