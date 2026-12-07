import json, re, sys
recs=[json.loads(l) for l in open(sys.argv[1])]
recs.sort(key=lambda r:r['idx'])
def headword(r):
    cands=[]
    for it in r['items']:
        if 30 <= it['y'] <= 100 and it['x'] < 200:
            t=it['text'].strip()
            # headword alone or word + phonetic in one item
            m=re.match(r"^([A-Za-z][A-Za-z\-']{1,30})\s*(/.*)?$", t)
            if m and m.group(1).lower() not in ('bilibili',):
                cands.append((it['x'], m.group(1).lower()))
    if not cands: return None
    cands.sort()
    return cands[0][1]
segs=[]
cur=None
for r in recs:
    hw=headword(r)
    if hw and (cur is None or cur['word']!=hw):
        cur={'word':hw,'start':r['t_sec'],'end':r['t_sec'],'frames':[]}
        segs.append(cur)
    if cur is not None:
        cur['end']=r['t_sec']; cur['frames'].append(r)
# merge short noise segments (<2 frames) into previous
merged=[]
for s in segs:
    if merged and len(s['frames'])<2:
        merged[-1]['frames'].extend(s['frames']); merged[-1]['end']=s['end']
    else:
        merged.append(s)
out=[]
for s in merged:
    lines={}
    for r in s['frames']:
        for it in r['items']:
            if it['y']<35: continue
            t=it['text'].strip()
            key=re.sub(r'[^一-鿿A-Za-z]','',t)[:12]
            if key and (key not in lines or len(t)>len(lines[key])):
                lines[key]=t
    out.append({'word':s['word'],'start_sec':s['start'],'end_sec':s['end'],'lines':list(lines.values())})
json.dump(out, open(sys.argv[2],'w'), ensure_ascii=False, indent=1)
print(len(out),'words')
for w in out: print(w['word'], w['start_sec'], '-', w['end_sec'])
