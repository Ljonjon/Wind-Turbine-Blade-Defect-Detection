"""NumPy forward pass for the packaged YOLO11l artifact only.
One 640x640 RGB image at a time. NMS IoU 0.5, confidence > 0.25.
Weights are pinned before reading. No checkpoint-provided imports.
"""
import zipfile,pickle,io,numpy as np
from pathlib import Path
import hashlib
from PIL import Image, ImageOps
from boxes import convert
file = Path(__file__).resolve().parent/'models/best.pt'
SHA='69881c2702aea9f2725ac12a7afc8fe0aefd4240acdff20c3819e0b364d2b233'
payload=file.read_bytes()
if hashlib.sha256(payload).hexdigest()!=SHA:raise ValueError('Reference engine needs the v1.1.1 release weights')
z=zipfile.ZipFile(io.BytesIO(payload))
del payload
class Mod:pass
def tensor(t,off,shape,stride,*args):
 _,ty,key,_,n=t
 data=z.read('best/data/'+key)
 return np.ndarray(shape,dtype=ty,buffer=data,offset=off*np.dtype(ty).itemsize,strides=tuple(i*np.dtype(ty).itemsize for i in stride)).astype('f')
class Reader(pickle.Unpickler):
 def persistent_load(self,p):return p
 def find_class(self,m,c):
  if m=='torch' and c=='Size':return tuple
  if m=='collections' and c=='OrderedDict':return dict
  if m=='torch._utils':return {'_rebuild_parameter':lambda x,*a:x,'_rebuild_tensor_v2':tensor}[c]
  if m=='torch' and 'Storage' in c:return {'HalfStorage':'f2','LongStorage':'i8','FloatStorage':'f4'}[c]
  if m=='__builtin__' and c=='set':return set
  return type(c,(Mod,),{})
data=Reader(io.BytesIO(z.read('best/data.pkl'))).load()
model=data['model']
def ms(a):return list(a._modules.values())
layers=ms(ms(model)[0])
def soft(x):
 a=np.exp(x-x.max(-1,keepdims=True));return a/a.sum(-1,keepdims=True)
def cat(xs):return np.concatenate(xs,-1)
def f(m,x):
 c=type(m).__name__;a=ms(m)
 if c in ('Conv','DWConv','Sequential'):
  for b in a:x=f(b,x)
  return x
 if c=='Identity':return x
 if c=='SiLU':return x/(1+np.exp(np.minimum(-x,88)))
 if c=='BatchNorm2d':
  p,b=m._parameters,m._buffers
  return (x-b['running_mean'])*(p['weight']/np.sqrt(b['running_var']+m.eps))+p['bias']
 if c=='Conv2d':
  w,b=m._parameters.values();n,d,k,_=w.shape;s=m.stride[0];p=m.padding[0]
  if p:x=np.pad(x,((p,p),(p,p),(0,0)))
  z=np.lib.stride_tricks.sliding_window_view(x,(k,k),axis=(0,1))[::s,::s]
  h,l=z.shape[:2]
  if m.groups==1:y=(np.ascontiguousarray(z.transpose(0,1,3,4,2)).reshape(h*l,-1) @ np.ascontiguousarray(w.transpose(0,2,3,1)).reshape(n,-1).T).reshape(h,l,n)
  else:
   assert m.groups==n and d==1
   y=np.einsum('hwcij,cij->hwc',z,w[:,0])
  return y if b is None else y+b
 if c=='C3k2':
  t=list(np.split(f(a[0],x),2,-1))
  for block in ms(a[2]):t.append(f(block,t[-1]))
  return f(a[1],cat(t))
 if c=='C3k':return f(a[2],cat([f(a[3],f(a[0],x)),f(a[1],x)]))
 if c=='Bottleneck':return f(a[1],f(a[0],x))+(x if m.add else 0)
 if c=='SPPF':
  t=[f(a[0],x)]
  for _ in range(3):
   z=np.pad(t[-1],((2,2),(2,2),(0,0)),constant_values=-np.inf);t.append(np.lib.stride_tricks.sliding_window_view(z,(5,5),axis=(0,1)).max((-1,-2)))
  return f(a[1],cat(t))
 if c=='C2PSA':
  u,v=np.split(f(a[0],x),2,-1);return f(a[1],cat([u,f(a[2],v)]))
 if c=='PSABlock':
  x=x+f(a[0],x);return x+f(a[1],x)
 if c=='Attention':
  q,k,v=np.split(f(a[0],x).reshape(-1,m.num_heads,2*m.key_dim+m.head_dim).transpose(1,0,2),[m.key_dim,2*m.key_dim],-1)
  y=soft((q@k.transpose(0,2,1))*m.scale)@v
  return f(a[1],y.transpose(1,0,2).reshape(x.shape)+f(a[2],v.transpose(1,0,2).reshape(x.shape)))
 if c=='Upsample':return x.repeat(2,0).repeat(2,1)
 if c=='Concat':return cat(x)
 if c=='Detect':
  out=[]
  for i,xx in enumerate(x):
   dist=soft(f(ms(a[0])[i],xx).reshape(-1,4,16))@np.arange(16,dtype='f')
   scores=1/(1+np.exp(-f(ms(a[1])[i],xx).reshape(-1,5)))
   for r in np.where(scores.max(1)>.25)[0]:
    j,l=divmod(int(r),xx.shape[1]);box=((np.array([l,j,l,j])+.5+dist[r]*[-1,-1,1,1])*(8<<i))
    out.append((float(scores[r].max()),int(scores[r].argmax()),box))
  keep=[]
  for p,k,b in sorted(out,key=lambda t:-t[0]):
   if all(k!=j or iou(b,u)<=.5 for _,j,u in keep):keep.append((p,k,b))
  return [[p,k,b.clip(0,640).tolist()] for p,k,b in keep]
 raise ValueError(c)
def iou(a,b):
 a,b=np.array(a),np.array(b);inter=np.maximum(0,np.minimum(a[2:],b[2:])-np.maximum(a[:2],b[:2])).prod()
 return inter/((a[2:]-a[:2]).prod()+(b[2:]-b[:2]).prod()-inter+1e-10)
def run(x):
 xs=[x]
 for i,m in enumerate(layers):
  v=lambda j:xs[j+1 if j>=0 else j]
  xs.append(f(m,[v(j) for j in m.f] if isinstance(m.f,list) else v(m.f)))
 return xs[-1]

def predict(path):
    with Image.open(path) as im:
        rgb=ImageOps.exif_transpose(im).convert("RGB")
        if rgb.size!=(640,640):raise ValueError("Reference mode requires 640 x 640")
        boxes=[dict(class_id=k,name=model.names[k],confidence=p,xyxy=b) for p,k,b in run(np.asarray(rgb,dtype='f')/255)]
    obj=dict(image=path.name,height_width=[640,640],count=len(boxes),boxes=boxes)
    convert(obj)
    return obj
