import io,json,zipfile,argparse
from pathlib import Path
import numpy as np
p=argparse.ArgumentParser();p.add_argument('--root',default='.');a=p.parse_args();root=Path(a.root)
text=(root/'data/CTU_Subject_1_All.txt').read_text(encoding='utf-8-sig')
trials=[];name=None;points=[]
def flush():
 if len(points)<2:return
 x=np.array(points);vectors=x[:,:3];norm=np.linalg.norm(vectors,axis=1);valid=np.isfinite(x).all(1)&(norm>1e-6);x=x[valid];vectors=vectors[valid]/norm[valid,None]
 if len(x)<2:return
 angles=np.degrees(np.arccos(np.clip(vectors@vectors[0],-1,1)));trials.append(dict(stimulus=name,n_samples=len(x),median_angle=float(np.median(angles)),points=np.column_stack((x[:,-1],angles)).round(4).tolist()))
for line in text.splitlines():
 if not line.strip():continue
 if ';' not in line:flush();name=line.strip();points=[]
 else:
  try:
   q=[float(t.strip()) for t in line.split(';')]
   if len(q)==4:points.append(q)
  except ValueError:pass
flush();(root/'web/trajectories.json').write_text(json.dumps({'source':'Zenodo Dataset.zip / Data_CTU.zip / CTU_Subject_1_All.txt','scope':'Single participant illustration only; vectors are combined direction records, not isolated head motion. No linkage to Venice demo.','trials':trials},indent=2));print('trials',len(trials),'samples',sum(q['n_samples'] for q in trials))
