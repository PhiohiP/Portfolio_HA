"""Do results, scripts and the simulator still match? Quick scripts are run again in a copy; slow ones are held by hashes."""
import json, os, re, shutil, subprocess, sys, tempfile, numpy as np, pytest
from vac.aircraft import PUB
sys.path.insert(0, 'scripts'); MF = __import__('38_manifest'); J = lambda f, r='.': json.load(open(f'{r}/results/{f}.json'))
STALE = MF.stale()
@pytest.mark.parametrize('r', sorted(MF.pairs()))
def test_result_is_current(r): assert r not in STALE, f'{r}: {STALE[r]} changed after it was made; rerun its script, then scripts/38_manifest.py'
def close(a, b, w=''):
    if isinstance(a, dict): assert a.keys() == b.keys(), w; [close(a[k], b[k], f'{w}/{k}') for k in a]
    elif isinstance(a, list): assert len(a) == len(b), w; [close(x, y, f'{w}/{i}') for i, (x, y) in enumerate(zip(a, b))]
    elif isinstance(a, (int, float)) and not isinstance(a, bool): assert a == pytest.approx(b, rel=1e-5, abs=1e-8), w
    else: assert a == b, w
@pytest.fixture(scope='module')
def copy():
    d = tempfile.mkdtemp(); R = os.path.join(d, 'r'); shutil.copytree('.', R, ignore=shutil.ignore_patterns('*.step', 'qjj*', 'lk_out', '.git', 'run', '*.png', '*.glb', '__pycache__')); yield R; shutil.rmtree(d)
@pytest.mark.parametrize('script,result', [('31_flaps_controls', 'flaps_controls'), ('33_panel_layout', 'panel_layout'), ('32_tail_strength', 'tail_strength'), ('36_control_system', 'control_system'), ('39_tail_combined', 'tail_combined'), ('10_tail_engine', 'tail_engine'), ('23_fatigue', 'fatigue')])
def test_quick_script_returns_the_stored_result(copy, script, result):
    subprocess.run([sys.executable, f'scripts/{script}.py'], cwd=copy, env=dict(os.environ, PYTHONPATH='.'), check=True, capture_output=True); close(J(result), J(result, copy))
def test_tail_stress_by_hand():
    T = J('tail_strength')['tailplane']; c = PUB['ctr']; assert T['stress']*1e6 == pytest.approx(1.5*T['M']/(.85*.12*c*.45*c*1.4e-3), rel=1e-6)          # ultimate load on the smeared plate
def test_text_quotes_the_margins():
    U = J('uncertainty')['wing margin']; P, T, S = J('panel_layout'), J('tail_strength'), J('strength'); t = open('compliance/REPORT.md').read()+open('compliance/ABOUT.md').read()
    assert U['nominal'] == pytest.approx(min(P['margin_with_shear'])) == pytest.approx(min(S['margins']['compression'][:15])); f = 100*U['share_failing']
    assert all(f'{float(x):.0f}' == f'{f:.0f}' for x in re.findall(r'about (\d+)% of the samples', t)) and re.search(r'about \d+% of the samples', t)
    assert f"margin {T['tailplane']['margin']:.2f}" in t and f"{T['tailplane, design plate']['margin']:+.2f}" in t and f"{min(P['pinned_with_shear']):.2f}" in t and f"{S['short_gust']['margin']:.2f}" in t
JS = """import {Plane,Pilot,euler,bump} from './sim/web/physics.js';const g=()=>-9,c=()=>[0,0,0],h=1/240,r={};
for(const kt of [120,190]){const a=new Plane({p:[0,914,0],hdg:Math.PI/2,kt}),p=new Pilot();p.it=1;for(let i=0;i<240*20;i++){p.fly(a,{alt:914,hdg:Math.PI/2,kt},h);a.step(h,c,g)}r['pitch '+kt]=euler(a.q).pitch*57.29578;if(kt===190){const x=a.p[0]+300;let m=0,l=9;for(let i=0;i<1200;i++){p.fly(a,{alt:914,hdg:Math.PI/2,kt},h);a.step(h,q=>[0,15.24*bump(q[0]-x),0],g);m=Math.max(m,a.n);l=Math.min(l,a.n)}r.gust=[m,l]}}
const w=new Plane({p:[0,3.2,0],hdg:Math.PI/2,kt:68,mass:6940});let W=0,D=9;for(let i=0;i<240*4;i++){w.c.pitch=0;w.step(h,c,()=>-9);W=Math.max(W,w.n);D=Math.min(D,w.p[1])}r.water=[W,D,Math.hypot(w.v[0],w.v[2])];
const l=new Plane({p:[0,2000,0],kt:190});l.loseWing(1,4.8);for(let i=0;i<240;i++)l.step(h,c,g);r.roll=l.w[0];console.log(JSON.stringify(r))"""
@pytest.mark.skipif(not shutil.which('node'), reason='needs node')
def test_simulator_numbers_are_pinned():
    r = json.loads(subprocess.run(['node', '--input-type=module', '-e', JS], capture_output=True, text=True, check=True).stdout); p = json.load(open('tests/simulator_pins.json')); close(json.loads(json.dumps(r)), p)
