"""Pair same-class detections on five samples; do not evaluate against ground truth."""
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from blade import ROOT,detector,infer
def overlap(a,b):
    def area(v):return (v[2]-v[0])*(v[3]-v[1])
    inter=max(0,min(a[2],b[2])-max(a[0],b[0]))*max(0,min(a[3],b[3])-max(a[1],b[1]))
    return inter/(area(a)+area(b)-inter)
def compare(run):
    ok=True
    for path in sorted((ROOT/'samples/images').glob('*.jpg')):
        expected=json.loads((ROOT/'samples/results'/path.with_suffix('.json').name).read_text())['boxes']
        found=run(path)['boxes']
        matches=len(expected)==len(found)
        low=1;delta=0
        for b in expected:
            candidates=[q for q in found if q['class_id']==b['class_id']]
            if not candidates:
                matches=False;break
            q=max(candidates,key=lambda x:overlap(x['xyxy'],b['xyxy']))
            found.remove(q)
            low=min(low,overlap(q['xyxy'],b['xyxy']))
            delta=max(delta,abs(q['confidence']-b['confidence']))
        good=matches and low>=.95 and delta<=.02
        print(path.name,'OK' if good else 'CHECK', 'matched=',matches,'min_iou=',round(low,5),'max_score_delta=',round(delta,6))
        ok &= good
    return 0 if ok else 1
if __name__=='__main__':
    if '--reference' in sys.argv:
        from reference_cpu import predict
        sys.exit(compare(predict))
    m=detector(ROOT/'models/best.pt')
    sys.exit(compare(lambda p:infer(m,p)))
