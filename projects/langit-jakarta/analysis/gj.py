import subprocess,datetime as dt,os,time,sys
a,b=map(dt.date.fromisoformat,sys.argv[1:3]); d=a
while d<=b:
    f=f'gj/{d}.csv'
    if not os.path.exists(f):
        subprocess.run(['curl','-sSf','--compressed','-m','40','-A','student-research (screening Indonesia, one file per second)','-o',f,f'https://gpsjam.org/data/{d}-h3_4.csv']); time.sleep(1)
    d+=dt.timedelta(1)
