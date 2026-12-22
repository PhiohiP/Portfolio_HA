import json,urllib.request as U,os,sys,concurrent.futures as cf
H={'User-Agent':'portfolio-build'}; g=lambda u:U.urlopen(U.Request(u,headers=H),timeout=90).read()
def info(a): return json.loads(g('https://api.polyhaven.com/files/'+a))
def tex(a,res='1k'):
    d=info(a); o=[]
    for k in('Diffuse','nor_gl','Rough','AO','arm','Displacement'):
        if k in d and res in d[k]:
            f=d[k][res].get('jpg') or d[k][res].get('png'); p=f'/home/claude/as/ph/{a}_{k}.'+f['url'].rsplit('.',1)[1]
            if not os.path.exists(p): open(p,'wb').write(g(f['url']))
            o.append((k,f['size']//1024))
    return a,o
def model(a,res='1k'):
    d=info(a)['gltf'][res]['gltf']; r=f'/home/claude/as/ph/{a}/'; os.makedirs(r,exist_ok=True)
    for n,u in [(a+'.gltf',d['url'])]+[(k,v['url']) for k,v in d['include'].items()]:
        p=r+n; assert '..' not in n; os.makedirs(os.path.dirname(p),exist_ok=True)
        if not os.path.exists(p): open(p,'wb').write(g(u))
    j=json.load(open(r+a+'.gltf')); return a,sum(j['accessors'][p['indices']]['count']//3 for m in j['meshes'] for p in m['primitives']),[ (m['name'],[p.get('material') for p in m['primitives']]) for m in j['meshes']][:6]
if __name__=='__main__':
    f={'t':tex,'m':model}[sys.argv[1]]
    with cf.ThreadPoolExecutor(6) as x:
        for r in x.map(lambda a:(lambda:f(a))() ,sys.argv[2:]): print(r)
