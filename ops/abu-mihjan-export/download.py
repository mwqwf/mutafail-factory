import json,subprocess as sp,sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
def download(item):
 k,v=item
 if v['status']!='done':return
 out=Path('clips')/f'{int(k):02}.mp4'
 if out.exists():return
 tmp=out.with_suffix('.part')
 r=sp.run(['curl','-fsSL','--retry','2','--max-time','100',v['url'],'-o',str(tmp)],capture_output=True)
 if r.returncode or tmp.stat().st_size<1000: print('download failed',k,flush=True);return
 if sp.run(['ffprobe','-v','error','-show_entries','stream=width,height','-of','csv=p=0',str(tmp)],stdout=sp.DEVNULL,stderr=sp.DEVNULL).returncode: print('decode failed',k,flush=True);return
 tmp.replace(out);print('ok',k,flush=True)
for name in sys.argv[1:]:
 with ThreadPoolExecutor(6) as pool:list(pool.map(download,json.load(open(name)).items()))

