import argparse,json
from pathlib import Path
import numpy as np
p=argparse.ArgumentParser();p.add_argument('--root',default='.');a=p.parse_args();root=Path(a.root);d=json.loads((root/'web/robustness.json').read_text());v=json.loads((root/'web/viewports.json').read_text());rng=np.random.default_rng(2026);ids=sorted(set(r['image'] for r in d['rows']));res={'n_images':len(ids),'n_rows':len(d['rows']),'n_negative_rows':len(d['negatives']),'n_policy_rows':len(d['policies']),'n_viewports':18,'n_viewport_conditions':len(v['rows']),'bootstrap':10000,'seed':2026};indices=rng.integers(0,len(ids),(10000,len(ids)))
def avg(rs,k):return float(np.mean([r[k] for r in rs]))
def estimate(values):
 x=np.array(values);return {'mean':float(x.mean()),'ci95':np.quantile(x[indices].mean(1),[.025,.975]).tolist()}
base=[r for r in d['rows'] if r['threshold']==.5 and r['prompt']=='canonical'];look={(r['image'],r['condition']):r for r in base};res['conditions']={};res['paired_iou_drop']={}
for c in d['meta']['conditions']:
 res['conditions'][c]={k:estimate([look[i,c][k] for i in ids]) for k in ['iou','recall','false_overlay','brier','ece']};res['paired_iou_drop'][c]=estimate([look[i,c]['iou']-look[i,'clean']['iou'] for i in ids])
res['thresholds']={}
for t in [.3,.5,.7]:
 rs=[r for r in d['rows'] if r['threshold']==t and r['prompt']=='canonical'];ns=[r for r in d['negatives'] if r['threshold']==t];res['thresholds'][str(t)]={k:avg(rs,k) for k in ['iou','recall','false_overlay']};res['thresholds'][str(t)]['absent_false_overlay']=avg(ns,'false_overlay_fraction')
res['prompts']={q:{k:avg([r for r in d['rows'] if r['threshold']==.5 and r['prompt']==q],k) for k in ['iou','recall','brier']} for q in ['canonical','template','synonym']}
res['policies']={q:{k:avg([r for r in d['policies'] if r['prompt']=='canonical' and r['policy']==q],k) for k in ['visible_pixel_fraction','alpha_weighted_occlusion','false_highlight_fraction','availability']} for q in ['fill','outline','focus20','focus50']};res['viewports']={}
for c in d['meta']['conditions']:
 rr=[r for r in v['rows'] if r['condition']==c];vals=[x for r in rr for x,on in zip(r['semantic_consistency'],r['reference_active']) if on];res['viewports'][c]={'ssim':avg(rr,'ssim'),'semantic_consistency':float(np.mean(vals)),'valid_query_comparisons':len(vals)}
res['caveats']=['Per-image paired bootstrap, 80 images; exploratory unadjusted intervals. Conditions are repeated measures, not independent samples.','One panorama, 18 correlated viewports: no scene-population CI.','Duty-cycle policies are analytical scenarios, not empirical improvements.','Canonical vs synonym differences may include changed query scope.','SSIM and all model metrics are technical proxies, not predicted subjective immersion.']
(root/'web/robustness_summary.json').write_text(json.dumps(res,indent=2));(root/'results/robustness_summary.json').write_text(json.dumps(res,indent=2));print(json.dumps(res,indent=2))
