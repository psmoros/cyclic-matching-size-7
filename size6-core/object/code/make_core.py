"""make_core.py (lens kernel7): cubes that cover 'the instance contains a size-3 core of class X' (core lists as
prefixes, irrelevant core edges allowed), for a kernel-only skeleton SRC (kernel X on agents 0..2, agents 3.. free).
A non-list kernel edge (a, x) (x a kernel agent of the next gender not in a's X-list) may sit ABOVE the last X-list
entry of a only if it is IRRELEVANT in the core prefix J, i.e. lies in no acceptable family of X + inserted edges.
For every maximal set S of non-list edges such that every edge of S lies in no acceptable family of X u S, one cube:
  * X-list order chains and 'last X-list entry above every free agent' (as make_kw.py);
  * for every non-list kernel edge (a, x) NOT in S: x below the last X-list entry of a (unit);
  * edges in S: unconstrained;  * sym: kernel agent 0 of gender h-1 ranks free agents of gender h increasingly ("nosym"
    cube carrying its own break; free agents are treated uniformly by all constraints, kernel agents are fixed).
The cube with S empty is K_n(X) itself (plus nothing). Union over maximal S covers every allowed S.
usage: make_core.py SRC OUT_SKEL OUT_CUBES.jsonl TAG"""
import sys, json, itertools
src, oskel, ocube, tag = sys.argv[1:5]
rows = []
for ln in open(src):
    s = ln.split('#')[0].strip()
    if s:
        rows.append([] if s == '-' else list(map(int, s.split())))
n = rows[0][0]
pre = [rows[1 + g * n:1 + (g + 1) * n] for g in range(3)]
free = list(range(3, n))
X = [[pre[g][i] for i in range(3)] for g in range(3)]
nonlist = [(g, i, x) for g in range(3) for i in range(3) for x in range(3) if x not in X[g][i]]
def edges_with(S):
    E = set((g, i, x) for g in range(3) for i in range(3) for x in X[g][i])
    return E | set(S)
def in_family(E, e):
    g, i, x = e  # agent i of gender g -> agent x of gender g+1
    for y in range(3):  # agent y of gender g+2
        if (g + 1, x, y) in E if g + 1 < 3 else ((g + 1) % 3, x, y) in E:
            if ((g + 2) % 3, y, i) in E:
                return True
    return False
def norm(E):
    return set(((g % 3), i, x) for g, i, x in E)
allowed = []
for r in range(len(nonlist) + 1):
    for S in itertools.combinations(nonlist, r):
        E = norm(edges_with(S))
        if all(not in_family(E, e) for e in S):
            allowed.append(set(S))
maximal = [S for S in allowed if not any(S < T for T in allowed)]
print('nonlist edges:', nonlist)
print('irrelevant single edges:', [e for e in nonlist if {e} in allowed])
print('allowed sets: %d, maximal: %s' % (len(allowed), [sorted(S) for S in maximal]))
with open(oskel, 'w') as fh:
    fh.write('# all-free n=%d skeleton for core cubes of %s\n%d\n' % (n, src, n))
    for g in range(3):
        for i in range(n):
            fh.write('-\n')
with open(ocube, 'w') as fh:
    for k, S in enumerate(sorted(maximal, key=lambda S: sorted(S))):
        ch = []
        for g in range(3):
            for i in range(3):
                L = X[g][i]
                if len(L) > 1:
                    ch.append([g, i, L])
                for f in free:
                    ch.append([g, i, [L[-1], f]])
        for (g, i, x) in nonlist:
            if (g, i, x) not in S:
                ch.append([g, i, [X[g][i][-1], x]])
        for h in range(3):
            ch.append([(h + 2) % 3, 0, free])
        fh.write(json.dumps(dict(name='%s_S%d' % (tag, k), nosym=True, S=sorted(S), chains=ch)) + '\n')
