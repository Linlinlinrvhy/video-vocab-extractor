#!/bin/bash
cd ~/workspace/cet4-video
declare -a S=(
"43678043796 d2s1"
"43678829683 d3s2"
"43679089086 d3s3"
"43679482110 d4s2"
"43679746673 d4s3"
"43679943931 d5s1"
"43680204382 d5s2"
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
done
echo BATCH3_ALL_DONE
