"""Skeleton builder for lens completion-cegar (run 2026-12-01-1705).
A skeleton = for every agent a strict PREFIX (its fixed top ranks); every unlisted agent of the next type is free
(ranked below the prefix, in an order chosen by the completion search).
Kernel H = Lerner Fig. 8 (as typed in RUN/out/scout_probe/probe_pairings.py); gadget shapes copied from that probe
(the dive's transcription of Lerner Figs. 1 and 5; NOT independently re-derived by this lens).
Skeleton file format (.skel): first line n; then 3n lines (men, women, dogs), each a prefix (indices of the next
type, best first) or '-' for an empty prefix; '#' comments. A .skel without '-' lines is also valid CYC3."""
import sys, itertools, json

H = {0: [(1, 1), (7, 2)], 1: [(2, 1), (5, 2)], 2: [(3, 1)], 3: [(4, 1), (1, 2)],
     4: [(5, 1), (8, 2), (2, 3)], 5: [(0, 1), (3, 2)], 6: [(4, 1)], 7: [(8, 1)], 8: [(0, 1), (6, 2)]}
RHO = {v: max(k for _, k in L) for v, L in H.items()}


def build_named(singles, doubles):
    """Returns (out, gender, role): out[v] = list of (target, rank); role[v] = description string."""
    out = {v: list(L) for v, L in H.items()}
    gender = {v: v % 3 for v in H}
    role = {v: 'K%d' % v for v in H}
    cnt = [0]

    def new(g, r):
        cnt[0] += 1
        nm = 'g%d' % cnt[0]
        gender[nm] = g % 3
        out[nm] = []
        role[nm] = r
        return nm
    for x in singles:
        g = gender[x]; rx = RHO[x] + 1; tag = 'S%d' % x
        cc, d = new(g + 1, tag + 'c'), new(g + 1, tag + 'd')
        a, b, t = new(g + 2, tag + 'a'), new(g + 2, tag + 'b'), new(g + 2, tag + 't')
        e, s = new(g, tag + 'e'), new(g, tag + 's')
        out[x] += [(cc, rx), (d, rx + 1)]
        out[cc] += [(a, 1), (b, 2)]; out[d] += [(a, 1), (b, 2), (t, 3)]
        out[a] += [(x, 1), (e, 2)]; out[b] += [(x, 1), (e, 2), (s, 3)]
        out[e] += [(cc, 1), (d, 2)]; out[s] += [(d, 1)]; out[t] += [(e, 1), (s, 2)]
    for x, z in doubles:
        g = gender[x]; rx, rz = RHO[x] + 1, RHO[z] + 1; tag = 'D%d%d' % (x, z)
        cc, d = new(g + 1, tag + 'c'), new(g + 1, tag + 'd')
        a, b, t, f = new(g + 2, tag + 'a'), new(g + 2, tag + 'b'), new(g + 2, tag + 't'), new(g + 2, tag + 'f')
        e, s = new(g, tag + 'e'), new(g, tag + 's')
        out[x] += [(cc, rx), (d, rx + 1)]; out[z] += [(cc, rz), (d, rz + 1)]
        out[cc] += [(a, 1), (b, 2), (f, 3)]; out[d] += [(a, 1), (b, 2), (t, 3)]
        out[a] += [(x, 1), (z, 2), (e, 3)]; out[b] += [(x, 1), (z, 2), (e, 3), (s, 4)]
        out[e] += [(cc, 1), (d, 2)]; out[s] += [(d, 1)]; out[t] += [(e, 1), (s, 2)]; out[f] += [(e, 1)]
    return out, gender, role


def to_lists(out, gender, role, delete=(), extra_free=(0, 0, 0)):
    """Delete the named agents (removing them from all prefixes, order kept) and add extra_free[g] fully free agents
    of gender g. Returns n, lists, names (or None if genders unbalanced)."""
    delete = set(delete)
    groups = [[v for v in out if gender[v] == g and v not in delete] for g in range(3)]
    for g in range(3):
        for k in range(extra_free[g]):
            groups[g].append('F%d_%d' % (g, k))
    if len(set(map(len, groups))) != 1:
        return None
    n = len(groups[0])
    idx = [{v: i for i, v in enumerate(G)} for G in groups]
    lists = []
    for g in range(3):
        lg = []
        for v in groups[g]:
            L = [w for w, _ in sorted(out.get(v, []), key=lambda p: p[1]) if w not in delete]
            lg.append([idx[(g + 1) % 3][w] for w in L])
        lists.append(lg)
    names = [[role.get(v, v) for v in G] for G in groups]
    return n, lists, names


def kernel_only(n):
    out = {v: list(L) for v, L in H.items()}
    gender = {v: v % 3 for v in H}
    role = {v: 'K%d' % v for v in H}
    return to_lists(out, gender, role, extra_free=(n - 3, n - 3, n - 3))


def write_skel(path, n, lists, names=None, comment=''):
    with open(path, 'w') as fh:
        if comment:
            for ln in comment.splitlines():
                fh.write('# ' + ln + '\n')
        fh.write('%d\n' % n)
        for g in range(3):
            for i, L in enumerate(lists[g]):
                tag = ('  # %s' % names[g][i]) if names else ''
                fh.write((' '.join(map(str, L)) if L else '-') + tag + '\n')


def read_skel(path):
    rows = []
    for ln in open(path):
        ln = ln.split('#', 1)[0].strip()
        if ln:
            rows.append([] if ln == '-' else [int(t) for t in ln.split()])
    n = rows[0][0]
    assert len(rows) == 3 * n + 1, 'bad line count'
    lists = [rows[1 + g * n: 1 + (g + 1) * n] for g in range(3)]
    for g in range(3):
        for L in lists[g]:
            assert len(set(L)) == len(L) and all(0 <= a < n for a in L)
    return n, lists
