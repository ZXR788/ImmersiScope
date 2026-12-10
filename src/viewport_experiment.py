"""360-degree viewport presentation benchmark; no subjective score prediction."""
import argparse,json,math,time
from pathlib import Path
import numpy as np
from PIL import Image
import torch
from transformers import CLIPSegProcessor,CLIPSegForImageSegmentation
from scipy.ndimage import gaussian_filter
from robustness import CONDITIONS,degrade

def viewport(pano,yaw,pitch,fov=80,n=256):
 a=np.asarray(pano);h,w=a.shape[:2];coords=(np.arange(n)+.5)/n*2-1;xx,yy=np.meshgrid(coords,-coords);t=math.tan(math.radians(fov/2));v=np.stack([xx*t,yy*t,-np.ones_like(xx)],-1);v/=np.linalg.norm(v,axis=-1,keepdims=True);pa,ya=np.radians([pitch,yaw]);x,y,z=v[...,0],v[...,1],v[...,2];y,z=np.cos(pa)*y-np.sin(pa)*z,np.sin(pa)*y+np.cos(pa)*z;x,z=np.cos(ya)*x+np.sin(ya)*z,-np.sin(ya)*x+np.cos(ya)*z;u=(np.arctan2(x,-z)/(2*np.pi)+.5)*w-.5;vv=(.5-np.arcsin(np.clip(y,-1,1))/np.pi)*h-.5;x0=np.floor(u).astype(int);y0=np.floor(vv).astype(int);fx=u-x0;fy=vv-y0;y0=np.clip(y0,0,h-1);y1=np.minimum(y0+1,h-1);out=(a[y0,x0%w]*(1-fx)[...,None]*(1-fy)[...,None]+a[y0,(x0+1)%w]*fx[...,None]*(1-fy)[...,None]+a[y1,x0%w]*(1-fx)[...,None]*fy[...,None]+a[y1,(x0+1)%w]*fx[...,None]*fy[...,None]);return Image.fromarray(out.clip(0,255).astype('uint8'))
def ssim(a,b):
 a=np.asarray(a).astype(float)/255;b=np.asarray(b).astype(float)/255;a=a.mean(-1);b=b.mean(-1);m1=gaussian_filter(a,1.5);m2=gaussian_filter(b,1.5);s1=gaussian_filter(a*a,1.5)-m1*m1;s2=gaussian_filter(b*b,1.5)-m2*m2;s12=gaussian_filter(a*b,1.5)-m1*m2;return float((((2*m1*m2+.01**2)*(2*s12+.03**2))/((m1*m1+m2*m2+.01**2)*(s1+s2+.03**2))).mean())
def main():
 p=argparse.ArgumentParser();p.add_argument('--panorama',required=True);p.add_argument('--model',default='CIDAS/clipseg-rd64-refined');p.add_argument('--out',default='web');a=p.parse_args();out=Path(a.out);assets=out/'viewport_assets';assets.mkdir(parents=True,exist_ok=True);pano=Image.open(a.panorama).convert('RGB');device='cuda' if torch.cuda.is_available() else 'cpu';model=CLIPSegForImageSegmentation.from_pretrained(a.model).eval().to(device);proc=CLIPSegProcessor.from_pretrained(a.model);queries=['water','building','sky'];rows=[]
 for pitch in [-25,0,25]:
  for yaw in [-180,-120,-60,0,60,120]:
   im=viewport(pano,yaw,pitch);sid=f'y{yaw}_p{pitch}';reference=None
   for c in CONDITIONS:
    view=degrade(im,c);inputs=proc(text=queries,images=[view]*3,padding=True,return_tensors='pt').to(device)
    with torch.inference_mode():logit=model(**inputs).logits
    prob=torch.nn.functional.interpolate(logit[:,None],(256,256),mode='bilinear',align_corners=False).sigmoid()[:,0].cpu().numpy();pred=prob>=.5
    if c=='clean':reference=pred.copy()
    stability=[]
    for i in range(3):
     union=(pred[i]|reference[i]).sum();stability.append(float((pred[i]&reference[i]).sum()/union) if union else None)
     Image.fromarray((pred[i]*255).astype('uint8')).save(assets/f'{sid}_{c}_{queries[i]}.png')
    view.save(assets/f'{sid}_{c}.jpg',quality=92);rows.append(dict(viewport=sid,yaw=yaw,pitch=pitch,condition=c,ssim=ssim(im,view),semantic_consistency=stability,reference_active=[bool(m.any()) for m in reference],coverage=[float(m.mean()) for m in pred]))
   print(sid,flush=True)
 (out/'viewports.json').write_text(json.dumps({'meta':{'source':'Poly Haven Venice Sunset CC0; not the subjective-rating stimuli','n_viewports':18,'queries':queries,'fov':80,'viewport_size':256,'conditions':CONDITIONS,'note':'SSIM compares to original demo viewport; consistency compares to model clean prediction, not ground truth. Both-empty comparisons excluded.'},'rows':rows}));print('DONE',len(rows),flush=True)
if __name__=='__main__':main()
