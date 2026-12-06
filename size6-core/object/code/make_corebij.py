"""make_corebij.py (lens kernel7): CORE7 cubes (make_core.py, n = 7, nosym with own sort) x bijection first-choice cubes
(make_bij.py: free agents 3..6 of gender G have first choices forming a bijection onto free agents 3..6 of gender G+1).
usage: make_corebij.py CORE_CUBES.jsonl OUT.jsonl"""
import sys, json, itertools
src, out = sys.argv[1], sys.argv[2]
with open(out, 'w') as fh:
    for ln in open(src):
        if not ln.strip():
            continue
        c = json.loads(ln)
        for G in range(3):
            for p in itertools.permutations([3, 4, 5, 6]):
                ch = list(c['chains'])
                for k, t in enumerate(p):
                    ch += [[G, 3 + k, [t, y]] for y in range(7) if y != t]
                fh.write(json.dumps(dict(name='%s_%sbij_%d%d%d%d' % ((c['name'], 'MWD'[G]) + p), nosym=True, chains=ch)) + '\n')
