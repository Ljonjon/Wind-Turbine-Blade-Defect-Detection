"""Local blade inspection utilities."""
from pathlib import Path
from datetime import datetime
from collections import Counter
from itertools import groupby
import argparse, csv, hashlib, json, math, os, shutil, subprocess, sys


ROOT=Path(__file__).resolve().parent
from boxes import convert, FIELDS, require, NAMES
SAMPLE=ROOT/'samples/results/crack.json'
BATCH=ROOT/'samples/batch.csv'
def threshold(s):
    t = float(s)
    if not 0 <= t <= 1:
        raise argparse.ArgumentTypeError("Choose a value from 0 to 1")
    return t

def dump(path, obj):
    with path.open("x", encoding="utf-8") as stream:
        json.dump(obj, stream, indent=2, ensure_ascii=False, allow_nan=False)

def table(path, names, data):
    with path.open("x", encoding="utf-8-sig", newline="") as stream:
        w = csv.writer(stream)
        w.writerow(names)
        w.writerows(data)

def safe_name(s):
    return isinstance(s,str) and bool(s.strip()) and not s.lstrip().startswith(("=","+","-","@")) and not any(ch in s for ch in "\t\r\n")

def from_file(file):
    obj = json.loads(file.read_text(encoding="utf-8-sig"))
    require(isinstance(obj,dict) and isinstance(obj.get("demo",False),bool), "Invalid JSON object or demo flag")
    require(isinstance(obj.get("height_width"),list) and isinstance(obj.get("boxes"),list), "Need height_width and boxes")
    require(all(isinstance(b,dict) and isinstance(b.get("xyxy"),list) for b in obj["boxes"]), "Invalid box")
    require(safe_name(obj.get("image")), "Unsafe image name")
    convert(obj)
    return obj

def annotated_rows(obj, floor):
    return [r for r in convert(obj) if r[4] >= floor]

def svg(obj, floor):
    h,w = obj["height_width"]
    rows=annotated_rows(obj,floor)
    color="#0968d8"
    # Standalone vector layer. No image data is included.
    parts=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">',
           '<title>Teaching example</title>' if obj.get("demo") else '<title>Imported coordinates</title>']
    for _,_,k,name,p,x,y,x2,y2,dx,dy in rows:
        line="#d76509" if k==2 else color
        parts.append(f'<rect x="{x}" y="{y}" width="{dx}" height="{dy}" fill="{line}" fill-opacity=".10" stroke="{line}" stroke-width="2"/>')
        parts.append(f'<text x="{x}" y="{max(16,y-5)}" fill="{line}" font-family="sans-serif" font-size="15">{name} {p:.3f}</text>')
    if obj.get("demo"):
        parts.append(f'<text x="10" y="{max(14,h-12)}" fill="#6d7285" font-size="14">DEMO · {len(rows)} BOXES</text>')
    return "".join(parts)+"</svg>"

def stats(path, cut):
    with path.open(encoding="utf-8-sig",newline="") as stream:
        rows=list(csv.DictReader(stream))
    require(bool(rows),"No records")
    seen=set()
    scores=[]
    wrong=[]
    tp=fp=fn=tn=0
    for row in rows:
        name=row["filename"]
        require(safe_name(name) and name not in seen, "Duplicate or unsafe filename")
        seen.add(name)
        require(row["true_label"] in ("0","1"), "Missing true label: use labelled batch CSV")
        y=int(row["true_label"])
        p=float(row["erosion_prob"])
        require(0<=p<=1,"Invalid score")
        scores.append((p,y))
        pred=int(p>cut)
        if pred!=y: wrong.append([name,y,pred,p,"FN" if y else "FP"])
        if y and pred:tp+=1
        elif y:fn+=1
        elif pred:fp+=1
        else:tn+=1
    # Count positive/negative pairs once. Equal scores receive half credit.
    neg_before=0
    wins=0
    for _,group in groupby(sorted(scores),key=lambda x:x[0]):
        labels=[y for _,y in group]
        pos=sum(labels)
        neg=len(labels)-pos
        wins+=pos*(neg_before+0.5*neg)
        neg_before+=neg
    def div(x,y):return x/y if y else None
    return dict(n=len(rows),threshold=cut,tp=tp,tn=tn,fn=fn,fp=fp,review=tp+fp,
                accuracy=(tp+tn)/len(rows),precision=div(tp,tp+fp),recall=div(tp,tp+fn),
                f1=div(2*tp,2*tp+fp+fn),roc_auc=div(wins,(tp+fn)*(tn+fp))),wrong

def detector(path):
    path=path.resolve()
    require(path.is_file(), "Missing weights: select a trusted local detector")
    require(path.suffix.lower()==".pt" and path.stat().st_size>=1024,"Invalid weights")
    from ultralytics import YOLO
    model=YOLO(str(path))
    require(model.task=="detect" and model.names==dict(enumerate(NAMES)),"Detector task or class order mismatch")
    return model

def infer(model, path, conf=0.25, iou=0.5, imgsz=640, device="cpu"):
    results=model.predict(source=str(path.resolve()),conf=conf,iou=iou,imgsz=imgsz,device=device,verbose=False,save=False)
    require(len(results)==1 and results[0].boxes is not None,"Missing detection result")
    res=results[0]
    boxes=[dict(class_id=int(b.cls.item()),name=NAMES[int(b.cls.item())],confidence=float(b.conf.item()),
                xyxy=b.xyxy[0].tolist()) for b in res.boxes]
    obj=dict(image=path.name,height_width=list(res.orig_shape),count=len(boxes),boxes=boxes)
    convert(obj)
    return obj

def video(args,out):
    require(args.input.is_file(),"Missing video")
    require(args.input.suffix.lower() in ('.mp4','.mov','.avi','.mkv'),"Use a local MP4, MOV, AVI or MKV")
    require(1<=args.limit<=120 and 1<=args.step<=10000,"Use --limit 1..120 and --step 1..10000")
    ff=shutil.which("ffmpeg")
    require(ff is not None,"ffmpeg not found")
    model=detector(args.weights) if args.weights else None
    cmd=[ff,"-nostdin","-loglevel","error","-n","-protocol_whitelist","file","-i",str(args.input.resolve()),
         "-an","-vf",f"select=not(mod(n\\,{args.step}))","-fps_mode","vfr","-frames:v",str(args.limit),
         "-start_number","0","frame_%04d.png"]
    subprocess.run(cmd,cwd=out,check=True)
    frames=sorted(out.glob("frame_*.png"))
    require(frames,"No frames")
    records=[]
    for i,path in enumerate(frames):
        count=""
        if model is not None:
            obj=infer(model,path)
            count=obj["count"]
            dump(path.with_suffix(".json"),obj)
            path.with_suffix(".svg").write_text(svg(obj,0),encoding="utf-8")
        records.append([path.name,i*args.step,"detect" if model is not None else "sample_only",count])
    table(out/"frames.csv",["image","source_frame_zero_based","mode","box_count"],records)
    return dict(frames=len(frames),mode=records[0][2])

def decision(boxes,score,cut):
    require(0<=score<=1,"Invalid score")
    return dict(classes=sorted({b["name"] for b in boxes}),classifier_erosion=score>cut,
                erosion_prob=score, threshold=cut)

def joint(args,out):
    src=args.input.resolve()
    require(src.is_file() and src.suffix.lower() in (".jpg",".jpeg",".png") and safe_name(src.name),"Expected one local image")
    require(args.cls_python.is_file(),"Classifier interpreter missing")
    sha=lambda:hashlib.sha256(src.read_bytes()).hexdigest()
    original=sha()
    obj=infer(detector(args.weights),src)
    require(original==sha(),"Image changed during inference")
    command=[str(args.cls_python.absolute()),str(ROOT/"classify.py"),"--device","cpu","--image",str(src),"--threshold",str(args.threshold)]
    r=subprocess.run(command,cwd=ROOT,encoding="utf-8",capture_output=True,env={**os.environ,"PYTHONIOENCODING":"utf-8"})
    require(r.returncode==0,"Classifier failed: "+r.stderr[-600:])
    lines=[s[7:].strip() for s in r.stdout.splitlines() if s.startswith("Output:")]
    require(len(lines)==1,"No unique classification output")
    path=Path(lines[0]).resolve()
    require(path.parent==(ROOT/"outputs").resolve(),"Classification path mismatch")
    with (path/"predictions.csv").open(encoding="utf-8-sig",newline="") as stream:
        rows=list(csv.DictReader(stream))
    require(len(rows)==1 and rows[0]["filename"]==src.name and original==sha(),"Image mismatch")
    report=decision(obj["boxes"],float(rows[0]["erosion_prob"]),args.threshold)
    report.update(image=src.name,sha256=original,classification_run=path.name,task="five-class detection and independent erosion screening")
    dump(out/"boxes.json",obj)
    dump(out/"joint.json",report)
    return report

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    group=parser.add_subparsers(dest="action",required=True)
    for name in ("coords","csv","draw"):
        sub=group.add_parser(name)
        sub.add_argument("input",nargs="?",type=Path,default=SAMPLE)
        sub.add_argument("--min-score",type=threshold,default=0.0)
    sub=group.add_parser("stats")
    sub.add_argument("input",type=Path,nargs="?",default=BATCH)
    sub.add_argument("--threshold",type=threshold,default=0.5)
    sub=group.add_parser("video")
    sub.add_argument("input",type=Path)
    sub.add_argument("--step",type=int,default=30)
    sub.add_argument("--limit",type=int,default=10)
    sub.add_argument("--weights",type=Path)
    sub=group.add_parser("joint")
    sub.add_argument("input",type=Path)
    sub.add_argument("--cls-python",default=Path(sys.executable),type=Path)
    sub.add_argument("--weights",type=Path,default=ROOT/"models/best.pt")
    sub.add_argument("--threshold",type=threshold,default=0.5)
    args=parser.parse_args()
    out=ROOT/"outputs"/datetime.now().strftime(f"{args.action}_%Y%m%d_%H%M%S_%f")
    try:
        out.mkdir(parents=True,exist_ok=False)
        if args.action=="stats":
            result,errors=stats(args.input,args.threshold)
            dump(out/"metrics.json",result)
            table(out/"errors.csv",["filename","true_label","pred_label","erosion_prob","error"],errors)
        elif args.action=="video":result=video(args,out)
        elif args.action=="joint":result=joint(args,out)
        else:
            obj=from_file(args.input)
            rows=annotated_rows(obj,args.min_score)
            result=dict(source="teaching-example" if obj.get("demo") else "unverified-input",
                        image=obj["image"],count=len(rows),classes=dict(Counter(r[3] for r in rows)))
            if args.action=="coords":
                dump(out/"coordinates.json",dict(result,items=[dict(zip(FIELDS,r)) for r in rows]))
                if rows:print("First xyxy:",rows[0][5:9],"width / height:",rows[0][-2:])
            elif args.action=="csv":table(out/"boxes.csv",FIELDS,rows)
            else:(out/"overlay.svg").write_text(svg(obj,args.min_score),encoding="utf-8")
        dump(out/"complete.json",dict(command=args.action,input=args.input.name,result=result))
        print(json.dumps(result,ensure_ascii=False))
        print("Output:",out)
    except Exception as exc:
        print("STOP:",type(exc).__name__,str(exc),file=sys.stderr)
        return 1
    return 0

if __name__=="__main__":sys.exit(main())
