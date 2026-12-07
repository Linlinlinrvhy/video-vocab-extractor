#!/bin/bash
# usage: pipeline.sh <cid> <tag>
set -e
cd ~/workspace/cet4-video
CID=$1; TAG=$2
rm -f /tmp/bili_cookie.txt
python3 - << PY
import sys, urllib.parse, subprocess; sys.path.insert(0,'.')
from bili import playurl
dash=playurl($CID)
def mirror(u):
    p=urllib.parse.urlparse(u)
    return urllib.parse.urlunparse(p._replace(netloc='upos-sz-mirrorali.bilivideo.com'))
s=min(dash['video'], key=lambda x: x.get('bandwidth',0))
subprocess.run(['curl','-sL','--retry','3','--retry-delay','10','--retry-all-errors','-A','Mozilla/5.0','-e','https://www.bilibili.com/','-o','raw/${TAG}_video.m4s',mirror(s.get('baseUrl'))],check=True)
print('downloaded')
PY
mkdir -p frames_$TAG
ffmpeg -y -v error -i raw/${TAG}_video.m4s -vf fps=1/10 frames_$TAG/f_%04d.jpg
.venv/bin/python ocr_frames.py "frames_$TAG/f_*.jpg" ocr/${TAG}_ocr.jsonl
python3 parse_words.py ocr/${TAG}_ocr.jsonl ocr/${TAG}_words.json
echo PIPELINE_DONE_$TAG
