"""Real CLIPSeg inference on VOC validation; deterministic paired robustness benchmark."""
import argparse,json,time,hashlib,csv
from pathlib import Path
import numpy as np
from PIL import Image
import torch
from transformers import CLIPSegProcessor,CLIPSegForImageSegmentation
from scipy.ndimage import binary_erosion,binary_dilation,gaussian_filter
NAMES=['background','aeroplane','bicycle','bird','boat','bottle','bus','car','cat','chair','cow','dining table','dog','horse','motorbike','person','potted plant','sheep','sofa','train','television']
def scores(p,g,v):
 p=p&v;g=g&v; inter=(p&g).sum();union=(p|g).sum()
 bp=p^binary_erosion(p);bg=g^binary_erosion(g)
 prec=(bp&binary_dilation(bg,iterations=2)).sum()/max(bp.sum(),1)
 rec=(bg&binary_dilation(bp,iterations=2)).sum()/max(bg.sum(),1)
 return dict(iou=float(inter/max(union,1)),dice=float(2*inter/max(p.sum()+g.sum(),1)),boundary_f1=float(2*prec*rec/max(prec+rec,1e-9)))
def main():
 a=argparse.ArgumentParser();a.add_argument('--data',required=True);a.add_argument('--model',default='CIDAS/clipseg-rd64-refined');a.add_argument('--out',default='web');a.add_argument('--n',type=int,default=80);args=a.parse_args()
 root=Path(args.data);out=Path(args.out);(out/'assets').mkdir(parents=True,exist_ok=True)
 torch.manual_seed(2026);device='cuda' if torch.cuda.is_available() else 'cpu'
 processor=CLIPSegProcessor.from_pretrained(args.model);model=CLIPSegForImageSegmentation.from_pretrained(args.model).to(device).eval()
 ids=sorted((root/'ImageSets/Segmentation/val.txt').read_text().split());rng=np.random.default_rng(2026);rng.shuffle(ids);ids=ids[:args.n]
 rows=[];samples=[]
 def predict(image,prompts):
  inp=processor(text=prompts,images=[image]*len(prompts),padding=True,return_tensors='pt').to(device)
  if device=='cuda':torch.cuda.synchronize()
  t=time.perf_counter()
  with torch.inference_mode():logit=model(**inp).logits
  if logit.ndim==2:logit=logit[None]
  prob=torch.nn.functional.interpolate(logit[:,None],size=(256,256),mode='bilinear',align_corners=False).sigmoid()[:,0].cpu().numpy()
  if device=='cuda':torch.cuda.synchronize()
  return prob.mean(0),1000*(time.perf_counter()-t)
 for k,sid in enumerate(ids):
  im=Image.open(root/'JPEGImages'/f'{sid}.jpg').convert('RGB').resize((256,256));gt=np.array(Image.open(root/'SegmentationClass'/f'{sid}.png').resize((256,256),Image.Resampling.NEAREST))
  classes=[int(c) for c in np.unique(gt) if 0<c<21 and (gt==c).sum()>=128]
  if not classes:continue
  cls=classes[k%len(classes)];name=NAMES[cls];valid=gt!=255;g=gt==cls
  prompts=[name,f'a photo of a {name}',f'the {name} in the scene']
  # Geometric perturbation is translation with exact overlap, not a real video.
  shifted=Image.fromarray(np.roll(np.array(im),12,axis=1));overlap=valid.copy();overlap[:,-12:]=False
  record={'id':sid,'class':name,'split':'calibration' if k<16 else 'test','methods':{}}
  im.save(out/'assets'/f'{sid}.jpg');Image.fromarray((g*255).astype('uint8')).save(out/'assets'/f'{sid}_gt.png')
  for method in ['single','ensemble','smooth']:
   ps=prompts[:1] if method=='single' else prompts
   p,ms=predict(im,ps);q,ms2=predict(shifted,ps);q=np.roll(q,-12,axis=1)
   if method=='smooth':
    t=time.perf_counter();p=gaussian_filter(p,1.5);q=gaussian_filter(q,1.5);ms+=1000*(time.perf_counter()-t)
   # Fixed a-priori threshold: no test tuning.
   mask=p>=.5;qm=q>=.5;metrics=scores(mask,g,valid);metrics['consistency']=scores(mask,qm,overlap)['iou'];metrics['latency_ms']=ms;metrics['foreground_fraction']=float(mask.mean());metrics['shift_iou']=scores(qm,g,overlap)['iou']
   row=dict(image=sid,category=name,split=record['split'],method=method,**metrics);rows.append(row);record['methods'][method]=metrics
   Image.fromarray((mask*255).astype('uint8')).save(out/'assets'/f'{sid}_{method}.png');Image.fromarray((qm*255).astype('uint8')).save(out/'assets'/f'{sid}_{method}_shift.png')
  samples.append(record);print(k,sid,name,flush=True)
  (out/'results.json').write_text(json.dumps({'samples':samples,'rows':rows,'meta':{'model':args.model,'device':device,'seed':2026,'threshold':.5,'translation_px':12,'note':'Real inference; 2D proxy benchmark, no human participants.'}},ensure_ascii=False))
 with (out/'metrics.csv').open('w') as f:
  w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
 print('DONE',len(samples),flush=True)
if __name__=='__main__':main()
