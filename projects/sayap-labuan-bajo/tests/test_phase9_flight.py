"""The flight simulator behind the web page, run headless in node: the strip model must give the rule gust, fly level, and roll when a wing is lost."""
import json, shutil, subprocess, pytest
from vac import kit
JS = """import {Plane,Pilot,euler,bump} from './sim/web/physics.js';const g=()=>-9,c=()=>[0,0,0],h=1/240;
const fly=(U)=>{const a=new Plane({p:[0,914,0],hdg:Math.PI/2,kt:190}),p=new Pilot();p.it=1;for(let i=0;i<240*15;i++){p.fly(a,{alt:914,hdg:Math.PI/2,kt:190},h);a.step(h,c,g)}const x=a.p[0]+300;let m=0;for(let i=0;i<240*5;i++){p.fly(a,{alt:914,hdg:Math.PI/2,kt:190},h);a.step(h,q=>[0,U*bump(q[0]-x),0],g);m=Math.max(m,a.n)}return [m,a.eas()/.514444,a.p[1],euler(a.q).bank]};
const l=new Plane({p:[0,2000,0],kt:190});l.loseWing(1,4.8);let r=0;for(let i=0;i<480;i++){l.step(h,c,g);r=Math.max(r,Math.abs(l.w[0]))}
console.log(JSON.stringify({calm:fly(0),gust:fly(15.24),roll:r}))"""
@pytest.mark.skipif(not shutil.which('node'), reason='needs node')
def test_flight_model():
    r = json.loads(subprocess.run(['node', '--input-type=module', '-e', JS], capture_output=True, text=True, check=True).stdout); n, kt, alt, bank = r['calm']; assert abs(n-1) < .06 and abs(alt-914) < 60 and abs(bank) < .02
    a = json.load(open('kit/aircraft/n219_class.json')); _, q = kit.first_checks(a); rule = 1+kit.gust_n(q, 6397, 41.5, 3000, 50, r['gust'][1]); assert abs(r['gust'][0]-rule)/rule < .14      # dynamic solution against 23.341
    assert r['roll'] > .8
