import math
NAMES = ("corrosion","crack","oil leakage","pin hole","surface damage")
FIELDS = ("source","image","class_id","name","confidence","xmin","ymin","xmax","ymax","width","height")

def require(cond, msg):
    if not cond:
        raise ValueError(msg)

def is_number(x):
    return type(x) in (int,float) and math.isfinite(x)

def convert(d):
    source = "teaching-example" if d.get("demo") else "unverified-input"
    image = d["image"]
    require(isinstance(image,str) and image.strip() and not image.lstrip().startswith(("=","+","-","@")) and not any(c in image for c in "\r\n\t"),"Invalid image name")
    h,w=d["height_width"]
    require(all(type(i)==int and i>0 for i in (w,h)), "Invalid image size")
    boxes=d["boxes"]
    require(isinstance(boxes,list) and type(d["count"])==int and len(boxes)==d["count"],"Box count mismatch")
    out=[]
    for box in boxes:
        i=box["class_id"]
        require(type(i)==int and 0<=i<len(NAMES) and box["name"]==NAMES[i],"Class mismatch")
        p=box["confidence"]
        require(is_number(p) and 0<=p<=1,"Invalid score")
        x1,y1,x2,y2=box["xyxy"]
        require(all(is_number(n) for n in (x1,y1,x2,y2)) and 0<=x1<x2<=w and 0<=y1<y2<=h,"Invalid xyxy")
        out.append([source,image,i,NAMES[i],p,x1,y1,x2,y2,x2-x1,y2-y1])
    return out

