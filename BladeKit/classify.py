"""Screen a single image for erosion."""
from blade import ROOT,threshold,require,table
import argparse,sys
from datetime import datetime
from pathlib import Path
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--image',type=Path,default=ROOT/'samples/images/crack.jpg')
    p.add_argument('--weights',type=Path,default=ROOT/'models/erosion_v1.pth')
    p.add_argument('--threshold',type=threshold,default=.5)
    p.add_argument('--device',default='cpu')
    a=p.parse_args()
    require(a.image.is_file() and a.weights.is_file(),'Check image and classifier weights')
    import torch,timm
    from torchvision import transforms as T
    from PIL import Image,ImageOps
    m=timm.create_model('convnext_base.fb_in1k',pretrained=False,num_classes=2)
    m.load_state_dict(torch.load(a.weights,map_location='cpu',weights_only=True))
    m.to(a.device).eval()
    tf=T.Compose([T.Resize((640,640)),T.ToTensor(),T.Normalize([.485,.456,.406],[.229,.224,.225])])
    with Image.open(a.image) as im,torch.inference_mode():
        prob=m(tf(ImageOps.exif_transpose(im).convert('RGB'))[None].to(a.device)).softmax(1)[0,1].item()
    out=ROOT/'outputs'/datetime.now().strftime('classify_%Y%m%d_%H%M%S_%f')
    out.mkdir(parents=True)
    table(out/'predictions.csv',['filename','true_label','pred_label','erosion_prob'],[[a.image.name,'',int(prob>a.threshold),prob]])
    print('Output:',out)
    print('erosion_prob',prob,'alert',prob>a.threshold)
if __name__=='__main__':
    try:main()
    except Exception as e:sys.exit(f'STOP: {e}')
