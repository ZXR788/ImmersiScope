"""Experience-oriented semantic assistance stress test. Real model inference."""
import argparse,json,csv,time,io
from pathlib import Path
import numpy as np
from PIL import Image,ImageFilter
import torch
from transformers import CLIPSegProcessor,CLIPSegForImageSegmentation
from scipy.ndimage import binary_erosion,binary_dilation
from experiment import NAMES,scores
CONDITIONS=['clean','jpeg60','jpeg30','jpeg10','blur1','blur2','blur3','resize128','resize64']
SYNONYMS=['background','airplane','bike','bird','boat','bottle','bus','automobile','cat','seat','cow','dinner table','dog','horse','motorcycle','human','plant in a pot','sheep','couch','train','TV monitor']
def degrade(im,c):
 if c.startswith('jpeg'):
  b=io.BytesIO();im.save(b,format='JPEG',quality=int(c[4:]));b.seek(0);return Image.open(b).convert('RGB')
 if c.startswith('blur'):return im.filter(ImageFilter.GaussianBlur(float(c[4:])))
 if c.startswith('resize'):
  n=int(c[6:]);return im.resize((n,n),Image.Resampling.BILINEAR).resize((256,256),Image.Resampling.BILINEAR)
 return im.copy()
def main():
 p=argparse.ArgumentParser();p.add_argument('--data',required=True);p.add_argument('--model',default='CIDAS/clipseg-rd64-refined');p.add_argument('--out',default='web');p.add_argument('--base',default='web/results.json');p.add_argument('--n',type=int,default=80);a=p.parse_args();root=Path(a.data);out=Path(a.out);assets=out/'robust_assets';assets.mkdir(parents=True,exist_ok=True)
 baseline=json.loads(Path(a.base).read_text());samples=[q for q in baseline['samples'] if q['split']=='test'][:a.n];device='cuda' if torch.cuda.is_available() else 'cpu';torch.manual_seed(2026);proc=CLIPSegProcessor.from_pretrained(a.model);model=CLIPSegForImageSegmentation.from_pretrained(a.model).eval().to(device);rows=[];policies=[];negatives=[];t0=time.time()
 for i,q in enumerate(samples):
  sid=q['id'];cls=NAMES.index(q['class']);im=Image.open(root/'JPEGImages'/f'{sid}.jpg').convert('RGB').resize((256,256));gt=np.array(Image.open(root/'SegmentationClass'/f'{sid}.png').resize((256,256),Image.Resampling.NEAREST));g=gt==cls;v=gt!=255
  absents=[k for k in range(1,21) if k not in np.unique(gt)];absent=absents[i%len(absents)];prompts=[NAMES[cls],f'a photo of a {NAMES[cls]}',SYNONYMS[cls],NAMES[absent]];cleans=None
  if i<12:Image.fromarray((g*255).astype('uint8')).save(assets/f'{sid}_gt.png')
  for cond in CONDITIONS:
   view=degrade(im,cond);batch=proc(text=prompts,images=[view]*4,padding=True,return_tensors='pt').to(device)
   if device=='cuda':torch.cuda.synchronize()
   tick=time.perf_counter()
   with torch.inference_mode():logits=model(**batch).logits
   prob=torch.nn.functional.interpolate(logits[:,None],(256,256),mode='bilinear',align_corners=False).sigmoid()[:,0].cpu().numpy()
   if device=='cuda':torch.cuda.synchronize()
   ms=(time.perf_counter()-tick)*1000
   if cond=='clean':cleans=prob.copy()
   if i<12:view.save(assets/f'{sid}_{cond}.jpg',quality=90)
   for j,kind in enumerate(['canonical','template','synonym']):
    pp=prob[j];brier=float(((pp[v]-g[v])**2).mean());ece=0.
    for low in np.arange(0,1,.1):
     mask=v&(pp>=low)&(pp<low+.1)
     if mask.any():ece+=mask.sum()/v.sum()*abs(float(pp[mask].mean())-float(g[mask].mean()))
    for threshold in [.3,.5,.7]:
     pred=pp>=threshold;metrics=scores(pred,g,v);tp=(pred&g&v).sum();fp=(pred&~g&v).sum();fn=(~pred&g&v).sum();metrics.update(precision=float(tp/max(tp+fp,1)),recall=float(tp/max(tp+fn,1)),false_overlay=float(fp/v.sum()),coverage=float((pred&v).sum()/v.sum()),consistency=scores(pred,cleans[j]>=threshold,v)['iou'],brier=brier,ece=float(ece))
     rows.append(dict(image=sid,category=q['class'],condition=cond,prompt=kind,threshold=threshold,**metrics,batch4_latency_ms=ms))
     if i<12:Image.fromarray((pred*255).astype('uint8')).save(assets/f'{sid}_{cond}_{kind}_{int(threshold*100)}.png')
    pred=pp>=.5;edge=pred^binary_erosion(pred);dilated=binary_dilation(edge);error=pred&~g&v
    for policy,alpha,rendered,duty in [('fill',.45,pred,1.),('outline',.9,dilated,1.),('focus20',.45,pred,.2),('focus50',.45,pred,.5)]:
     # Counterfactual duty cycle, equal across all conditions; not measured user demand.
     policies.append(dict(image=sid,condition=cond,prompt=kind,policy=policy,visible_pixel_fraction=float(duty*(rendered&v).sum()/v.sum()),alpha_weighted_occlusion=float(duty*alpha*(rendered&v).sum()/v.sum()),false_highlight_fraction=float(duty*(rendered&~g&v).sum()/v.sum()),target_visible_fraction=float(duty*(rendered&g&v).sum()/max((g&v).sum(),1)),availability=duty))
   for threshold in [.3,.5,.7]:negatives.append(dict(image=sid,condition=cond,absent_query=NAMES[absent],threshold=threshold,false_overlay_fraction=float(((prob[3]>=threshold)&v).sum()/v.sum())))
  print(i+1,sid,flush=True)
 payload={'meta':{'n_images':len(samples),'conditions':CONDITIONS,'thresholds':[.3,.5,.7],'prompts':['canonical','template','synonym'],'seed':2026,'elapsed_seconds':time.time()-t0,'note':'Technical proxies, no new subjective measurement. Focus policies are analytical duty-cycle scenarios, not measured human behavior.'},'samples':samples[:12],'rows':rows,'policies':policies,'negatives':negatives}
 (out/'robustness.json').write_text(json.dumps(payload));
 for filename,rr in [('robustness.csv',rows),('policies.csv',policies),('negatives.csv',negatives)]:
  with (out/filename).open('w') as f:w=csv.DictWriter(f,fieldnames=rr[0].keys());w.writeheader();w.writerows(rr)
 print('DONE',len(rows),len(policies),len(negatives),flush=True)
if __name__=='__main__':main()
