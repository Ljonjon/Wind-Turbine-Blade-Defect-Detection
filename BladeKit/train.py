"""Create a new training run or evaluate validation data."""
from blade import ROOT,NAMES,detector,require
from pathlib import Path
import argparse,sys
from datetime import datetime
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('mode',choices=['train','val'])
    p.add_argument('--data',type=Path,default=ROOT/'datasets/new-fans-defect')
    p.add_argument('--weights',type=Path,default=ROOT/'models/best.pt')
    p.add_argument('--epochs',type=int,default=20)
    p.add_argument('--batch',type=int,default=2)
    p.add_argument('--device',default='cpu')
    a=p.parse_args()
    require(a.batch>0 and a.epochs>0,'Use positive batch and epochs')
    import yaml
    root=a.data.resolve()
    for folder in ['train','valid']:
        for kind in ['images','labels']:
            require(any((root/folder/kind).glob('*.*')),f'Missing {folder}/{kind}')
    for cfg in [root/'data.yaml',ROOT/'configs/data.yaml']:
        require(yaml.safe_load(cfg.read_text(encoding='utf-8-sig'))['names']==list(NAMES),'Class list mismatch')
    run=ROOT/'outputs'/datetime.now().strftime('%Y%m%d_%H%M%S_%f')
    run.mkdir(parents=True)
    cfg=run/'data.yaml'
    cfg.write_text('path: '+__import__('json').dumps(root.as_posix(),ensure_ascii=False)+'\n'+(ROOT/'configs/data.yaml').read_text(),encoding='utf8')
    m=detector(a.weights)
    opts=dict(data=str(cfg),imgsz=640,device=a.device,batch=a.batch,workers=0,project=str(run),name=a.mode)
    if a.mode=='train':m.train(epochs=a.epochs,**opts)
    else:m.val(split='val',**opts)
if __name__=='__main__':
    try:main()
    except Exception as e:sys.exit(f'STOP: {e}')
