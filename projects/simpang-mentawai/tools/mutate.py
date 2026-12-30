"""Plant one small error at a time in src/daa.c and see whether the unit tests
notice. Survivors are then given to the NASA comparison. Prints survivors."""
import shutil, re, subprocess, sys, os, concurrent.futures as cf
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = sys.argv[1] if len(sys.argv) > 1 else '/tmp/dai/C++'
src = open(R + '/src/daa.c').read(); start = src.index('/* [LLR-01]')
code = re.sub(r'/\*.*?\*/', lambda m: re.sub(r'[^\n]', ' ', m.group()), src, flags=re.S)
RULES = [(r' < ', [' <= ', ' > ']), (r' <= ', [' < ', ' > ']), (r' > ', [' >= ', ' < ']), (r' >= ', [' > ', ' < ']), (r' == ', [' != ']), (r' \+ ', [' - ']), (r' - ', [' + ']), (r' \* ', [' / ']), (r' / ', [' * ']), (r' \+= ', [' -= ']), (r' -= ', [' += ']), (r'&&', ['||']), (r'\|\|', ['&&']), (r'\btrue\b', ['false']), (r'\bfalse\b', ['true']), (r'\(!', ['(']), (r'f_min\(', ['f_max(']), (r'f_max\(', ['f_min(']), (r'= -(?=[^=])', ['= ']), (r'\+\+;', ['--;']), (r'\b0\.0F\b', ['1.0F']), (r'\b1\.0F\b', ['1.1F']), (r'(?<= = )0;', ['1;']), (r'\b3\)', ['4)']), (r'DAA_WARNING;', ['DAA_CAUTION;']), (r'DAA_DEGRADED;', ['DAA_OK;']), (r'DAA_FAIL;', ['DAA_OK;'])]
M = []
for pat, reps in RULES:
    for m in re.finditer(pat, code):
        if m.start() > start:
            for r in reps: M.append((m.start(), m.end(), r))
M.sort()
def sh(c, t):
    try: return subprocess.run(c, shell=True, capture_output=True, text=True, timeout=t)
    except subprocess.TimeoutExpired: return None
def one(k):
    a, b, r = M[k]; d = f'/tmp/mut/{k}'; shutil.rmtree(d, ignore_errors=True); os.makedirs(d); shutil.copy(R + '/src/daa.h', d)
    open(d + '/daa.c', 'w').write(src[:a] + r + src[b:])
    for flags, obj in (('-O1', '/tmp/mut_quick.o'), ('-O2 -fsanitize=address,undefined -fno-sanitize-recover=all', '/tmp/mut_test.o')):   # a quick run first, then the full one with the checkers
        c = sh(f'gcc-14 -std=gnu99 -w {flags} -I{d} {d}/daa.c {obj} -lm -o {d}/t', 60)
        if c is None or (c.returncode and ('error:' not in c.stderr or 'memory' in c.stderr)): raise SystemExit('compiler trouble, not an answer: ' + (c.stderr[:300] if c else 'timeout'))
        if c.returncode: return k, 'invalid'
        t = sh(d + '/t 1', 120)
        if t is None: return k, 'unit'                 # never ends
        if t.returncode:
            if 'FAIL ' in t.stdout or 'runtime error' in t.stderr or 'ERROR: AddressSanitizer: ' in t.stderr and 'overflow' in t.stderr: return k, 'unit'
            if flags != '-O1': raise SystemExit(f'test {k} stopped without naming a failure: ' + (t.stdout[-200:] + t.stderr[:400]))
    shutil.copy(R + '/test/oracle.cpp', d)
    c = sh(f'g++ -O2 -w -I{d} -I{D}/include {d}/oracle.cpp {D}/lib/DAIDALUSv2.0.4.a -o {d}/o', 200)
    if c is None or c.returncode: raise SystemExit('comparison did not build: ' + (c.stderr[:500] if c else 'timeout'))
    o = sh(f'{d}/o 2000000 4000', 60)
    if o and not re.search(r'disagreements', o.stdout): return k, 'oracle'
    if o is None: return k, 'oracle'
    x = re.search(r'disagreements (\d+)', o.stdout), re.search(r'\((\d+\.\d+) %\)', o.stdout), re.search(r'of these (\d+)', o.stdout)
    if int(x[0][1]) > 0 or float(x[1][1]) < 99.7 or int(x[2][1]) > 0: return k, 'oracle'
    return k, 'SURVIVED'
# Survivors that cannot change behaviour, each with the reason. Keyed by source text.
EQ = {
 ('< (d * d)) && ((du * du) < (h * h))', ' <= '): 'differs only at exactly the edge of the reach',
 ('if (mem[k].seen < seen) {', ' <= '): 'equal counts, same value',
 ('(DAA_SAME_D * DAA_SAME_D)', ' <= '): 'differs only at exactly 152.4 m', ('(DAA_SAME_H * DAA_SAME_H)', ' <= '): 'differs only at exactly 30.5 m', ('near = daa_sep(de, dn, du) < 1.0F', ' <= '): 'differs only at exactly 1',
 ('side += s;', ' -= '): 'swaps the left and the right turn; both are judged', ('const bool frozen = hold', '||'): 'without a hold and with nothing live there is nothing in the picture, so nothing asks for a change', ('(m->age > 1.0F)', '1.1F'): 'ages here are whole seconds',
 ('mem[k].s.u - m->s.u) < 1.0F', ' <= '): 'differs only at exactly 1',
 ('if (f_abs(rel->vu) < W_EPS)', ' <= '): 'differs only at exactly 0.001 m/s; both branches are valid there',
 ('if (a > A_EPS)', ' >= '): 'differs only at exactly 0.0001 m2/s2; both branches are valid there',
 ('(x < 0.0F) ? -x : x', ' <= '): 'at 0 both give 0', ('(a < b) ? a : b', ' <= '): 'equal inputs, same value', ('(a > b) ? a : b', ' >= '): 'equal inputs, same value',
 ('float   best_dot =', ' / '): 'DIR_N[0] is 1, so times and divide agree', ('if (dot > best_dot)', ' >= '): 'exact tie between two headings, both equally near',
 ('if (alt < target)', ' <= '): 'at the target both give the target', ('choice_t best =', '1.1F'): 'any start value below zero loses to a score', ('int32_t  best_cost = 0;', '1;'): 'not read before it is written',
 ('for (j = 0; j < DAA_N_ALT', ' <= '): 'repeats the mission height at higher cost, never chosen', ('for (i = 0; i < DAA_N_DIR; i++) {', ' <= '): 'heading 36 flies as heading 0 at no lower cost, first one wins',
 ('((diff < 0) ? (DAA_LEFT', ' <= '): 'at 0 the cost becomes 1 for every height alike, so the order is the same', ('float now = -1.0F', '1.1F'): 'any value below zero loses to a score',
 ('if (mission >= DAA_CLEAR_GAIN)', ' > '): 'differs only at exactly 1.2', ('DAA_START_T, STRAIGHT) < DAA_START_LEVEL', ' <= '): 'differs only at exactly 0.8',
 ('if ((now < 1.0F)', ' <= '): 'differs only at exactly 1; a new search keeps the volume clear too',
 ('if (c.score > need)', ' >= '): 'differs only at an exact tie'}
def reason(k):
    a, b, r = M[k]; ln = src.count('\n', 0, a); line = src.split('\n')[ln]
    return next((w for (t, q), w in EQ.items() if t in line and q == r), None)
assert subprocess.run(f'gcc-14 -std=gnu99 -O2 -w -DLESS=10 -I{R}/src -c {R}/test/test_daa.c -o /tmp/mut_quick.o', shell=True).returncode == 0
assert subprocess.run(f'gcc-14 -std=gnu99 -O2 -w -fsanitize=address,undefined -fno-sanitize-recover=all -I{R}/src -c {R}/test/test_daa.c -o /tmp/mut_test.o', shell=True).returncode == 0
M.insert(0, (start, start, ''))                 # control: the unchanged code must pass
assert one(0)[1] == 'SURVIVED', 'the unchanged code does not pass'
M.pop(0)
with cf.ThreadPoolExecutor(2) as ex: res = dict(ex.map(one, range(len(M))))
n = len(M); g = lambda v: [k for k in res if res[k] == v]
eq = [k for k in g('SURVIVED') if reason(k)]; miss = [k for k in g('SURVIVED') if not reason(k)]
print(f"planted {n}, do not compile {len(g('invalid'))}, caught by unit tests {len(g('unit'))}, caught only by the NASA comparison {len(g('oracle'))}, no effect on behaviour {len(eq)}, MISSED {len(miss)}")
for k in g('oracle') + eq + miss:
    a, b, r = M[k]; ln = src.count('\n', 0, a) + 1; print(res[k], 'line', ln, repr(src[a:b]), '->', repr(r), '|', src.split('\n')[ln - 1].strip(), '|', reason(k) or '')
sys.exit(bool(miss))
