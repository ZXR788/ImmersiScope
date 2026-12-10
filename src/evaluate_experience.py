"""Secondary analysis of public immersive panoramic quality ratings.
No new subjects, no generated MOS. Bootstrap resamples raters within each lab.
"""
import json,csv,re,argparse
from pathlib import Path
import numpy as np
import openpyxl

def rank(x):
 x=np.asarray(x);o=np.argsort(x);r=np.empty(len(x),float);i=0
 while i<len(x):
  j=i+1
  while j<len(x) and x[o[j]]==x[o[i]]:j+=1
  r[o[i:j]]=(i+j-1)/2;i=j
 return r

def corr(x,y):return float(np.corrcoef(x,y)[0,1])
def main():
 p=argparse.ArgumentParser();p.add_argument('--root',default='.');args=p.parse_args();root=Path(args.root);src=root/'data/SubjectiveScores_BUT+CTU.xlsx';s=openpyxl.load_workbook(src,data_only=True).active
 raw=[r for r in list(s.values)[2:] if isinstance(r[0],str)];x=np.array([r[1:67] for r in raw],float);assert x.shape==(100,66);assert np.isfinite(x).all();assert ((x>=1)&(x<=5)).all();ctu=x[:,:30].mean(1);but=x[:,30:].mean(1);mos=x.mean(1);published=np.array([r[69] for r in raw],float);error=float(abs(mos-published).max());discrepant=int((abs(mos-published)>.00051).sum())
 rng=np.random.default_rng(2026);B=10000;ix=rng.integers(0,30,(B,30));iy=rng.integers(30,66,(B,36));boots=(x[:,ix].sum(2)+x[:,iy].sum(2))/66;ci=np.quantile(boots,[.025,.975],axis=1);biasboot=(x[:,iy].mean(2)-x[:,ix].mean(2)).mean(0)
 items=[]
 for i,r in enumerate(raw):
  name=r[0];scene=next(z for z in ['02_hokkaido','biscayne','flowers','telescope','trains'] if z in name);codec='reference' if name.startswith('ref_') else re.search('(jxl|jpg|heic|avif)$',name).group(1)
  items.append(dict(id=name,scene=scene,codec=codec,mos=float(mos[i]),published_mos=float(published[i]),ctu=float(ctu[i]),but=float(but[i]),sd=float(x[i].std(ddof=1)),ci95=[float(ci[0,i]),float(ci[1,i])],histogram=[int((x[i]==v).sum()) for v in range(1,6)],ratings=x[i].astype(int).tolist()))
 halves=[]
 for b in range(1000):
  a=rng.permutation(30);c=rng.permutation(np.arange(30,66));left=np.r_[a[:15],c[:18]];right=np.r_[a[15:],c[18:]];r=corr(x[:,left].mean(1),x[:,right].mean(1));halves.append(2*r/(1+r))
 keep=np.array([q['codec']!='reference' for q in items]);scene_results=[]
 for scene in sorted(set(q['scene'] for q in items)):
  inds=[i for i,q in enumerate(items) if q['scene']==scene];scene_results.append(dict(scene=scene,n=len(inds),mean_mos=float(mos[inds].mean()),mean_lab_difference=float((but-ctu)[inds].mean()),pearson=corr(ctu[inds],but[inds])))
 result={'source':'https://zenodo.org/records/10422786','n_stimuli':100,'n_raters':66,'labs':{'CTU':30,'BUT':36},'rating_scale':[1,5],'bootstrap':B,'seed':2026,'max_mos_reconstruction_error':error,'n_mos_discrepancies':discrepant,'pearson':corr(ctu,but),'spearman':corr(rank(ctu),rank(but)),'pearson_without_references':corr(ctu[keep],but[keep]),'mean_lab_difference':float((but-ctu).mean()),'mean_lab_difference_ci95':np.quantile(biasboot,[.025,.975]).tolist(),'split_half_corrected_median':float(np.median(halves)),'split_half_corrected_interval':np.quantile(halves,[.025,.975]).tolist(),'scene_results':scene_results,'items':items,'method_note':'MOS CI: stratified rater bootstrap; paired global lab bias CI resamples entire rater profiles, preserving repeated stimuli. Split-half interval is variability across partitions, not a population CI. No causal codec comparison without bitrate matching.'}
 web=root/'web';(web/'experience.json').write_text(json.dumps(result,ensure_ascii=False,indent=2));(root/'results').mkdir(exist_ok=True)
 with (root/'results/experience_items.csv').open('w') as f:
  w=csv.writer(f);w.writerow(['id','scene','codec','mos','ctu','but','sd','ci_low','ci_high']);w.writerows([[q[k] for k in ['id','scene','codec','mos','ctu','but','sd']]+q['ci95'] for q in items])
 (root/'results/experience_summary.json').write_text(json.dumps({k:v for k,v in result.items() if k!='items'},ensure_ascii=False,indent=2));print(json.dumps({k:v for k,v in result.items() if k!='items'},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
