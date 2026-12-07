import urllib.request, json, sys, os
UA={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0 Safari/537.36','Referer':'https://www.bilibili.com/'}
def cookie():
    p='/tmp/bili_cookie.txt'
    if os.path.exists(p):
        return open(p).read().strip()
    req=urllib.request.Request('https://api.bilibili.com/x/frontend/finger/spi', headers=UA)
    with urllib.request.urlopen(req, timeout=15) as r: spi=json.load(r)['data']
    c=f'buvid3={spi["b_3"]}; buvid4={spi["b_4"]}; b_nut=100'
    open(p,'w').write(c); return c
def fetch(url):
    import time
    last=None
    for attempt in range(5):
        try:
            req=urllib.request.Request(url, headers={**UA,'Cookie':cookie(),'Referer':'https://www.bilibili.com/video/BV1c6sz61EFw'})
            with urllib.request.urlopen(req, timeout=30) as r: return json.load(r)
        except Exception as e:
            last=e
            time.sleep(20*(attempt+1))
    raise last
def pages():
    d=fetch('https://api.bilibili.com/x/web-interface/view?bvid=BV1c6sz61EFw')['data']
    return d['pages']
def playurl(cid):
    return fetch(f'https://api.bilibili.com/x/player/playurl?bvid=BV1c6sz61EFw&cid={cid}&fnval=4048&fourk=0')['data']['dash']
def download(url, out):
    req=urllib.request.Request(url, headers={**UA,'Referer':'https://www.bilibili.com/video/BV1c6sz61EFw'})
    with urllib.request.urlopen(req, timeout=60) as r, open(out,'wb') as f:
        while True:
            chunk=r.read(1<<20)
            if not chunk: break
            f.write(chunk)
    return os.path.getsize(out)
if __name__=='__main__':
    cid=int(sys.argv[1]); kind=sys.argv[2]  # video|audio
    dash=playurl(cid)
    streams=dash[kind]
    # video: pick lowest height; audio: pick lowest bandwidth (sufficient for speech / smaller)
    if kind=='video':
        s=min(streams, key=lambda x:(x.get('height',9999), x.get('bandwidth',0)))
    else:
        s=min(streams, key=lambda x:x.get('bandwidth',0))
    url=s.get('baseUrl') or s.get('base_url')
    out=sys.argv[3]
    print('stream', s.get('id'), s.get('width'), s.get('height'), s.get('bandwidth'))
    print('size', download(url, out), '->', out)
