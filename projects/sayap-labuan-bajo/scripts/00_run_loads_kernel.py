"""Run DLR's DC-3 jobs. usage: 00_run_loads_kernel.py <LoadsKernel clone> <output dir/> job [job ...]"""
import os, sys, time
from loadskernel import program_flow
src, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True); out = os.path.join(out, ''); os.chdir(src)
for j in sys.argv[3:]:
    t = time.time(); program_flow.Kernel(j, pre=True, main=True, post=False, path_input='doc/tutorials/DC3_model/JCLs/', path_output=out).run(); print(j, round(time.time()-t), 's')
