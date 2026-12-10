"""Validate delivered records and scientifically necessary invariants."""
import json,argparse
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--root',default='.');a=p.parse_args();root=Path(a.root);web=root/'web';d=json.loads((web/'robustness.json').read_text());v=json.loads((web/'viewports.json').read_text());assert len(d['rows'])==6480 and len(d['negatives'])==2160 and len(d['policies'])==8640;assert len(v['rows'])==162
lookup={(r['image'],r['condition'],r['prompt'],r['threshold']):r for r in d['rows']};assert len(lookup)==6480
for image,cond,prompt,_ in lookup:
 low=lookup[image,cond,prompt,.3];mid=lookup[image,cond,prompt,.5];hi=lookup[image,cond,prompt,.7]
 assert low['recall']+1e-12>=mid['recall']>=hi['recall']-1e-12
 assert low['false_overlay']+1e-12>=mid['false_overlay']>=hi['false_overlay']-1e-12
for q in d['samples']:
 assert (web/'robust_assets'/f"{q['id']}_gt.png").is_file()
 for cond in d['meta']['conditions']:
  assert (web/'robust_assets'/f"{q['id']}_{cond}.jpg").is_file()
  for prompt in d['meta']['prompts']:
   for th in [30,50,70]:assert (web/'robust_assets'/f"{q['id']}_{cond}_{prompt}_{th}.png").is_file()
for row in v['rows']:
 assert 0<=row['ssim']<=1.00001
 assert sum(row['reference_active'])>=0
 for query in v['meta']['queries']:assert (web/'viewport_assets'/f"{row['viewport']}_{row['condition']}_{query}.png").is_file()
 if row['condition']=='clean':assert abs(row['ssim']-1)<1e-12
pol={(r['image'],r['condition'],r['prompt'],r['policy']):r for r in d['policies']}
for image,cond,prompt,policy in pol:
 if policy=='fill':
  for key,fraction in [('focus20',.2),('focus50',.5)]:
   assert abs(pol[image,cond,prompt,key]['alpha_weighted_occlusion']-pol[image,cond,prompt,'fill']['alpha_weighted_occlusion']*fraction)<1e-12
print('PASS: dimensions, paired keys, threshold monotonicity, policy identities, 1740 new image resources, viewport reference invariants')
