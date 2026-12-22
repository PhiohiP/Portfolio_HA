import numpy as np
from scipy.spatial.transform import Rotation as Ro
def load(f,fps=60):
    L=open(f).read().split('\n'); N=[];st=[];i=0
    while True:
        p=L[i].split(); i+=1
        if not p: continue
        if p[0] in('ROOT','JOINT'): N.append(dict(n=p[1],p=st[-1] if st else -1)); st.append(len(N)-1)
        elif p[0]=='End': st.append(-9)
        elif p[0]=='OFFSET' and st[-1]>=0: N[st[-1]]['o']=np.array([float(x) for x in p[1:4]])
        elif p[0]=='OFFSET': N[st[-2]]['e']=np.array([float(x) for x in p[1:4]])
        elif p[0]=='CHANNELS': N[st[-1]]['c']=p[2:]
        elif p[0]=='}': st.pop()
        elif p[0]=='MOTION': break
    n=int(L[i].split()[1]); ft=float(L[i+1].split()[2]); M=np.array([[float(x) for x in l.split()] for l in L[i+2:i+2+n] if l.strip()]); k=max(1,round((1/fps)/ft)); M=M[1::k]
    R={};P={};c=0;names=[]
    for j in N:
        ch=j['c']; D=M[:,c:c+len(ch)]; c+=len(ch); t=np.tile(j['o'],(len(M),1)); r=[]
        for q,a in enumerate(ch):
            if a.endswith('position'): t[:,'XYZ'.index(a[0])]=D[:,q]+(j['o']['XYZ'.index(a[0])] if 0 else 0)
            else: r.append((a[0],D[:,q]))
        rr=Ro.from_euler(''.join(a for a,_ in r).upper(),np.stack([d for _,d in r],1),degrees=True); 
        if j['p']>=0: pr=R[N[j['p']]['n']]; R[j['n']]=pr*rr; P[j['n']]=P[N[j['p']]['n']]+pr.apply(t)
        else: R[j['n']]=rr;P[j['n']]=t
    S=.45/ 2.54*.0 + 0.0254/0.45; 
    return {j['n']:j for j in N},R,{k:v*S for k,v in P.items()},S
