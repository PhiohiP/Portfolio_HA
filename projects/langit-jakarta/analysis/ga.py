from final import *
from collections import Counter
hrs=Counter(); ln=Counter(); g=Counter(); wx=Counter()
for d in have:
    A=fl20.arrivals(d); GA=goaround(d); ev=d in bad
    for k,L in(('land',[v['t'] for v in A]),('ga',[t for t,_ in GA])):
        for t in L:
            h=int(t//1800); w=W[(d,h)]; st='gangguan' if ev and h in act[d] else ('hari gangguan, di luar jam' if ev else 'normal'); g[(st,'cuaca buruk' if w else 'cuaca biasa',k)]+=1
for s in('gangguan','hari gangguan, di luar jam','normal'):
    for w in('cuaca biasa','cuaca buruk'): a,b=g[(s,w,'ga')],g[(s,w,'land')]; print(s,'|',w,a,'dari',b,'= %.2f%%'%(100*a/max(b,1)))
# compare same half hours only, ordinary weather, exact by day bootstrap
rows=[]
for d in sorted(have&bad):
    hh={h for h in act[d] if not W[(d,h)]}; a=sum(int(t//1800) in hh for t,_ in goaround(d)); n=sum(int(v['t']//1800) in hh for v in fl20.arrivals(d)); ca=cn=0
    for c in near(d): h2={h for h in act[d] if not W[(c,h)]}; ca+=sum(int(t//1800) in h2 for t,_ in goaround(c)); cn+=sum(int(v['t']//1800) in h2 for v in fl20.arrivals(c))
    rows.append((a,n,ca,cn))
R=np.array(rows,float); f=lambda R:100*(R[:,0].sum()/R[:,1].sum()-R[:,2].sum()/R[:,3].sum()); b=[f(R[np.random.default_rng(i).integers(0,len(R),len(R))]) for i in range(5000)]; print(R.sum(0),'selisih poin %.2f'%f(R),np.round(np.percentile(b,[2.5,97.5]),2))
