import duckdb,time,os
c=duckdb.connect(); 
try: c.execute("INSTALL httpfs; LOAD httpfs; INSTALL spatial; LOAD spatial")
except Exception as e: print('ext',e)
c.execute("SET s3_region='us-west-2'; SET http_timeout=120000; SET threads=4; SET enable_progress_bar=false")
R='s3://overturemaps-us-west-2/release/2026-12-16.0/'
B="bbox.xmin<115.235 and bbox.xmax>115.115 and bbox.ymin<-8.69 and bbox.ymax>-8.82"
for th,ty in(('base','infrastructure'),('base','water'),('base','land'),('buildings','building'),('transportation','segment')):
    t=time.time(); f=ty+'.parquet'
    if os.path.exists(f): continue
    try: c.execute(f"copy (select * from read_parquet('{R}theme={th}/type={ty}/*') where {B}) to '{f}' (format parquet)"); print(ty,c.execute(f"select count(*) from '{f}'").fetchone(),round(time.time()-t),flush=True)
    except Exception as e: print(ty,'ERR',str(e)[:400],flush=True)
