"""Image-paired bootstrap, percentile 95% CI, no synthetic measurements."""
import json,argparse
from pathlib import Path
import numpy as np
p=argparse.ArgumentParser();p.add_argument('--web',default='web');a=p.parse_args();root=Path(a.web);d=json.loads((root/'results.json').read_text());rows=[r for r in d['rows'] if r['split']=='test'];methods=['single','ensemble','smooth'];keys=['iou','dice','boundary_f1','consistency','shift_iou','foreground_fraction','latency_ms'];rng=np.random.default_rng(2026);ids=sorted(set(r['image'] for r in rows));lookup={(r['image'],r['method']):r for r in rows};indices=rng.integers(0,len(ids),(10000,len(ids)));result={'n_test':len(ids),'bootstrap':10000,'seed':2026,'methods':{},'paired_differences':{}}
for m in methods:
 result['methods'][m]={}
 for k in keys:
  x=np.array([lookup[i,m][k] for i in ids]);ci=np.quantile(x[indices].mean(1),[.025,.975]);result['methods'][m][k]={'mean':float(x.mean()),'ci95':ci.tolist()}
for m,b in [('ensemble','single'),('smooth','ensemble'),('smooth','single')]:
 result['paired_differences'][m+' minus '+b]={}
 for k in keys:
  x=np.array([lookup[i,m][k]-lookup[i,b][k] for i in ids]);result['paired_differences'][m+' minus '+b][k]={'mean':float(x.mean()),'ci95':np.quantile(x[indices].mean(1),[.025,.975]).tolist()}
result['caveat']='Exploratory unadjusted confidence intervals; no population-level subjective experience inference. Latencies measured with shared GPU workload.'
(root/'analysis.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
