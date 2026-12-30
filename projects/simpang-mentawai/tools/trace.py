"""Check that every requirement has a parent, code and a test, both ways."""
import re, os, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); rd = lambda p: open(os.path.join(R, p)).read()
q = rd('docs/REQUIREMENTS.md'); code = rd('src/daa.c'); test = rd('test/test_daa.c'); bad = []
rows = re.findall(r'^\| ((?:SYS|HLR|LLR)-\d+) \| ([^|]*) \|', q, re.M); ids = {r[0] for r in rows}
par = {i: re.findall(r'(?:SYS|HLR)-\d+', p) for i, p in rows if not i.startswith('SYS')}
for i, ps in par.items():
    if not ps or any(p not in ids for p in ps): bad.append(f'{i}: no valid parent')
for i in ids:
    if not i.startswith('LLR') and not any(i in ps for ps in par.values()): bad.append(f'{i}: no child')
llr = {i for i in ids if i.startswith('LLR')}; inc = set(re.findall(r'\[(LLR-\d+)\]', code)); int_ = set(re.findall(r'LLR-\d+', ' '.join(re.findall(r'T\("([^"]*)"\)', test))))
bad += [f'{i}: no code' for i in llr - inc] + [f'{i}: no test' for i in llr - int_] + [f'{i}: in code or test but not a requirement' for i in (inc | int_) - llr]
print(f'{sum(i[0]=="S" for i in ids)} system, {sum(i[0]=="H" for i in ids)} high level, {len(llr)} low level; gaps: {len(bad)}'); print('\n'.join(bad)); sys.exit(bool(bad))
