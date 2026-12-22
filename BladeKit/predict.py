"""Predict one local image or a flat directory of images."""
from blade import ROOT, detector, infer, dump, threshold, safe_name, require
from pathlib import Path
from datetime import datetime
import argparse,sys
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source',type=Path,default=ROOT/'samples/images/crack.jpg')
    p.add_argument('--weights',type=Path,default=ROOT/'models/best.pt')
    p.add_argument('--conf',type=threshold,default=.25)
    p.add_argument('--iou',type=threshold,default=.5)
    p.add_argument('--imgsz',type=int,default=640)
    p.add_argument('--device',default='cpu')
    p.add_argument('--reference',action='store_true',help='Bundled model, 640x640 only, NumPy CPU')
    a=p.parse_args()
    if not 32<=a.imgsz<=2048 or a.imgsz%32:p.error('imgsz: 32..2048, multiple of 32')
    src=a.source
    files=sorted(f for f in (src.iterdir() if src.is_dir() else [src]) if f.is_file() and f.suffix.lower() in ('.jpg','.jpeg','.png'))
    require(files and all(safe_name(f.name) for f in files),'Check image paths and names (JPG or PNG)')
    if a.reference:
        require((a.weights.resolve(),a.imgsz,a.conf,a.iou,a.device)==(ROOT/'models/best.pt',640,.25,.5,'cpu'),'Reference mode uses default parameters only')
        from reference_cpu import predict
    else:
        model=detector(a.weights)
    from PIL import Image,ImageDraw,ImageOps
    out=ROOT/'outputs'/datetime.now().strftime('detect_%Y%m%d_%H%M%S_%f')
    out.mkdir(parents=True)
    print('Output:',out,flush=True)
    for i,file in enumerate(files,1):
        target=out if not src.is_dir() else out/f'{i:04d}'
        target.mkdir(exist_ok=True)
        data=predict(file) if a.reference else infer(model,file,a.conf,a.iou,a.imgsz,a.device)
        with Image.open(file) as raw:
            im=ImageOps.exif_transpose(raw).convert('RGB')
        require([im.height,im.width]==data['height_width'],'Orientation mismatch. Save as upright PNG.')
        draw=ImageDraw.Draw(im)
        for b in data['boxes']:
            x,y,r,t=b['xyxy']
            label=f"{b['name']} {b['confidence']:.2f}"
            width=max(2,round(min(im.size)/210))
            draw.rectangle([x,y,r,t],outline='#005bea',width=width)
            size=max(15,width*6)
            pos=(max(0,min(x,im.width-draw.textlength(label,font_size=size)-10)),max(0,y-size-10))
            box=draw.textbbox(pos,label,font_size=size)
            draw.rectangle((box[0],box[1]-3,box[2]+8,box[3]+3),fill='#005bea')
            draw.text((pos[0]+4,pos[1]),label,fill='white',font_size=size)
        im.save(target/'annotated.jpg',quality=95)
        dump(target/'boxes.json',data)
        print(file.name,data['count'],'boxes')
    dump(out/'complete.json',dict(images=len(files),options={k:str(v) for k,v in vars(a).items()}))
if __name__=='__main__':
    try:main()
    except Exception as e:sys.exit(f'STOP: {e}')
