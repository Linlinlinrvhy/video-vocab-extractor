import os, json, sys, glob
from rapidocr_onnxruntime import RapidOCR
pattern, outpath = sys.argv[1], sys.argv[2]
done = {}
if os.path.exists(outpath):
    for line in open(outpath):
        line=line.strip()
        if line:
            r=json.loads(line); done[r['frame']]=r
engine = RapidOCR()
frames = sorted(glob.glob(pattern))
with open(outpath,'a') as f:
    for i, fp in enumerate(frames):
        name=os.path.basename(fp)
        if name in done: continue
        result, _ = engine(fp)
        items=[]
        if result:
            for box, text, score in result:
                xs=[p[0] for p in box]; ys=[p[1] for p in box]
                items.append({'text':text,'score':round(float(score),3),'x':min(xs),'y':min(ys),'w':max(xs)-min(xs),'h':max(ys)-min(ys)})
        rec={'frame':name,'idx':i,'t_sec':i*10,'items':items}
        f.write(json.dumps(rec,ensure_ascii=False)+'\n'); f.flush()
        if i%20==0: print(i, name, flush=True)
print('done')
