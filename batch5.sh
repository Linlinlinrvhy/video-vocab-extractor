#!/bin/bash
cd ~/workspace/cet4-video
declare -a S=(
"43680401439 d5s3"
"43680728462 d6s1"
"43680927486 d6s2"
"43681188812 d6s3"
"43681386080 d7s1"
"43681583009 d7s2"
"43681779523 d7s3"
)
for entry in "${S[@]}"; do
  set -- $entry; cid=$1; tag=$2
  if [ -f "ocr/${tag}_words.json" ]; then echo "skip $tag (done)"; continue; fi
  echo "=== $tag $cid $(date) ==="
  bash pipeline.sh "$cid" "$tag" >> "pipeline_${tag}.log" 2>&1 < /dev/null
  echo "=== $tag done $(date) ==="
  sleep 120
done
echo BATCH5_ALL_DONE
