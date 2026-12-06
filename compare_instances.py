#!/usr/bin/env python3
"""Are two instances of three-sided matching with cyclic preferences the same up to renaming?

    python3 compare_instances.py                    # instance_n7.txt against the two files in other-instances/
    python3 compare_instances.py FILE_A FILE_B

Two instances are ISOMORPHIC here if one becomes the other after renaming the agents within each kind and, possibly,
rotating the three kinds (men -> women -> dogs -> men).  Rotation keeps the problem: each kind still ranks the next.

Method.  Fix a rotation and the image of man 0.  His list then fixes the image of every woman (the i-th woman on his
list must go to the i-th woman on the image's list); each woman's list fixes images of dogs, each dog's list images of
men, and so on until every agent has an image or two requirements disagree.  So only 3 * n starting choices need to be
tried, and each is followed to the end.  Python 3 standard library only.  File format: see README.md."""
import sys


def read(path):
    rows = [ln.split('#')[0].split() for ln in open(path)]
    rows = [[int(t) for t in r] for r in rows if r]
    n = rows[0][0]; lists = rows[1:]
    assert len(rows[0]) == 1 and len(lists) == 3 * n and all(sorted(r) == list(range(n)) for r in lists), 'bad file'
    return n, [lists[:n], lists[n:2 * n], lists[2 * n:]]


def isomorphism(A, B, n):
    """A[s][a] is the list of agent a of kind s, over kind (s + 1) % 3.  Returns (rotation, maps) or None."""
    for rot in range(3):
        Br = [B[(s + rot) % 3] for s in range(3)]
        for image in range(n):
            maps = [{0: image}, {}, {}]
            ok, changed = True, True
            while ok and changed:
                changed = False
                for s in range(3):
                    src, dst = maps[s], maps[(s + 1) % 3]
                    for a, b in list(src.items()):
                        for x, y in zip(A[s][a], Br[s][b]):
                            if x in dst:
                                if dst[x] != y: ok = False; break
                            elif y in dst.values():
                                ok = False; break
                            else:
                                dst[x] = y; changed = True
                        if not ok: break
                    if not ok: break
            if ok and all(len(m) == n for m in maps):
                return rot, maps
    return None


def main():
    args = sys.argv[1:]
    here = __file__.rsplit('/', 1)[0] if '/' in __file__ else '.'
    if len(args) == 2:
        pairs = [(args[0], args[1])]
    else:
        ours = here + '/instance_n7.txt'
        a = here + '/other-instances/atashbar_n7_first.txt'; b = here + '/other-instances/atashbar_n7_second.txt'
        pairs = [(ours, ours), (ours, a), (ours, b), (a, b)]
    for p, q in pairs:
        n, A = read(p); m, B = read(q)
        res = isomorphism(A, B, n) if n == m else None
        print('%s vs %s: %s' % (p.split('/')[-1], q.split('/')[-1], 'isomorphic' if res else 'NOT isomorphic'))


if __name__ == '__main__':
    main()
