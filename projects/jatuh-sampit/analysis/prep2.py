exec(open('v2.py').read().split('# ---- real self-supervised set')[0].replace('rng=np.random.default_rng(1)','rng=np.random.default_rng(1)'))
R=json.load(open('v2_results.json'));out=[]
for L in(24,48,72):
 ks,E=R[f'DEC_{L}']
 for i,k in enumerate(ks):
    rt=ref_all[k][0];iss=rt-L;z=low[k];z=z[(z[:,3]<=iss)&(z[:,0]>iss-24*6)]
    out.append(dict(name=ref_all[k][3],h=[[round(float(t-iss),1),round(float(a-Re),1)] for t,a in z[:,:2]],phys=round(L*(1+E['physics'][i]),1),ml=round(L*(1+E['sim+real'][i]),1),ref=L))
json.dump(out,open('web/december.json','w'),separators=(',',':'));print(len(out),np.mean([abs(o['ml']-48) for o in out]),np.mean([abs(o['phys']-48) for o in out]),out[0])
