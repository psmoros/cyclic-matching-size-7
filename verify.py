#!/usr/bin/env python3
"""Exhaustive check, straight from the definition, that an instance of three-sided matching with cyclic preferences
has no weakly stable matching.  Python 3 standard library only.

    python3 verify.py                 # instance_n7.txt: expects 0 weakly stable matchings; then the control
    python3 verify.py FILE            # any instance in the same format
    python3 verify.py FILE --plain    # no pruning at all: every one of the (n!)^2 matchings is tested (slow)

Definition.  n men, n women, n dogs.  Each man ranks all women, each woman all dogs, each dog all men (strict, complete).
A matching is a set of n disjoint triples (man, woman, dog).  A triple (m, w, d) BLOCKS a matching if m strictly prefers
w to his woman, w strictly prefers d to her dog, and d strictly prefers m to its man.  A matching is WEAKLY STABLE if
no triple blocks it.

The default search assigns a woman and a dog to man 0, 1, 2, ... in turn and abandons a partial matching as soon as a
triple made only of already-matched agents blocks it (such a triple still blocks every extension).  So it covers all
(n!)^2 matchings.  Every matching it reports is re-tested by is_weakly_stable()."""
import itertools, os, sys, time


def read(path):
    rows = [ln.split('#')[0].split() for ln in open(path)]
    rows = [[int(t) for t in r] for r in rows if r]
    n = rows[0][0]; lists = rows[1:]
    assert len(rows[0]) == 1 and len(lists) == 3 * n and all(sorted(r) == list(range(n)) for r in lists), 'bad file'
    return n, lists[:n], lists[n:2 * n], lists[2 * n:]


def ranks(lists):                       # rank[a][b] = position of b in a's list; smaller is better
    return [{b: i for i, b in enumerate(l)} for l in lists]


def is_weakly_stable(n, rm, rw, rd, W, D):
    """W[m] = the woman of man m, D[w] = the dog of woman w.  Tests all n^3 triples."""
    man_of_dog = [None] * n
    for m in range(n): man_of_dog[D[W[m]]] = m
    for m in range(n):
        for w in range(n):
            for d in range(n):
                if rm[m][w] < rm[m][W[m]] and rw[w][d] < rw[w][D[w]] and rd[d][m] < rd[d][man_of_dog[d]]:
                    return False
    return True


def search(n, men, women, dogs):
    rm, rw, rd = ranks(men), ranks(women), ranks(dogs)
    W = [None] * n; D = [None] * n; Mn = [None] * n; used_w = [False] * n; used_d = [False] * n
    found = []; nodes = 0

    def blocked(k):                     # is there a blocking triple among the agents of men 0..k?
        ms = range(k + 1); ws = [W[m] for m in ms]; ds = [D[w] for w in ws]
        for m in ms:
            for w in ws:
                if rm[m][w] < rm[m][W[m]]:
                    for d in ds:
                        if rw[w][d] < rw[w][D[w]] and rd[d][m] < rd[d][Mn[d]]: return True
        return False

    def rec(k):
        nonlocal nodes
        if k == n:
            assert is_weakly_stable(n, rm, rw, rd, W, D); found.append((W[:], D[:])); return
        for w in range(n):
            if used_w[w]: continue
            for d in range(n):
                if used_d[d]: continue
                nodes += 1
                W[k] = w; D[w] = d; Mn[d] = k; used_w[w] = used_d[d] = True
                if not blocked(k): rec(k + 1)
                used_w[w] = used_d[d] = False; W[k] = None; D[w] = None; Mn[d] = None
    rec(0)
    return found, nodes


def plain(n, men, women, dogs):
    rm, rw, rd = ranks(men), ranks(women), ranks(dogs); count = total = 0
    for W in itertools.permutations(range(n)):
        for D in itertools.permutations(range(n)):
            total += 1
            if is_weakly_stable(n, rm, rw, rd, W, D): count += 1
    return count, total


if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    files = args or [os.path.join(here, 'instance_n7.txt'), os.path.join(here, 'control_n7.txt')]
    for path in files:
        n, men, women, dogs = read(path); t0 = time.time()
        if '--plain' in sys.argv:
            count, total = plain(n, men, women, dogs)
            print('%s: n = %d, all %d matchings tested one by one, weakly stable: %d (%.0f s)'
                  % (os.path.basename(path), n, total, count, time.time() - t0))
        else:
            found, nodes = search(n, men, women, dogs)
            print('%s: n = %d, exhaustive search (%d partial matchings visited), weakly stable matchings: %d (%.0f s)'
                  % (os.path.basename(path), n, nodes, len(found), time.time() - t0))
    if not args:                        # the stored matching of the control, tested from the definition on both files
        fam = [ln.split('#')[0].split() for ln in open(os.path.join(here, 'control_n7_matching.txt'))]
        fam = [[int(t) for t in f] for f in fam if f]
        for name in ('control_n7.txt', 'instance_n7.txt'):
            n, men, women, dogs = read(os.path.join(here, name))
            W = [None] * n; D = [None] * n
            for m, w, d in fam: W[m] = w; D[w] = d
            assert sorted(W) == list(range(n)) and sorted(D) == list(range(n))
            print('control_n7_matching.txt on %s: weakly stable = %s'
                  % (name, is_weakly_stable(n, ranks(men), ranks(women), ranks(dogs), W, D)))
