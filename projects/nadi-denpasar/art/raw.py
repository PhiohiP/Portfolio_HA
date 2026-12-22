import numpy as np,sys,glob,os,json
for n in sys.argv[1:]:
    d=np.load(f'/home/claude/as/build/{n}.npz'); o=f'/home/claude/as/build/{n}'
    np.hstack([d['P'],d['N'],d['U'],d['K'].astype(float),d['W']]).astype('<f4').tofile(o+'.v'); d['I'].astype('<u4').tofile(o+'.i'); d['T'].astype('<u4').tofile(o+'.t')
