import json,glob,datetime as dt,numpy as np,os
E={}; 
for f in sorted(glob.glob('events/*.json')): d=json.load(open(f)); E[d['day']]=d
L=json.load(open('screen.json'))['list']; wd=lambda d:dt.date.fromisoformat(d).strftime('%a')
if __name__=='__main__':
    for k in('Jakarta','Singapore'):
        print(k)
        for d,e in E.items():
            hh=e[k]['hh']; fl=d in L[k]; act=[i for i,(a,b,*_) in enumerate(hh) if b>=4 and b/a>=.1]
            print(d,wd(d),'FLAG' if fl else 'ctrl','bad/all',e[k]['day'][1],e[k]['day'][0],'| active half hours',len(act),'WIB:',' '.join(f"{(i//2+7)%24:02d}{'30' if i%2 else '00'}({100*hh[i][1]//hh[i][0]})" for i in act))
