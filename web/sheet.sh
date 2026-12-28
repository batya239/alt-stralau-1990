#!/bin/zsh
# sheet.sh outdir views.json : render views and make 2-column sheets of four
cd ~/alt-stralau-1990/web; node cam.mjs $1 $2 || exit 1
l=($(python3 -I -c "import json,sys;print(' '.join('$1/'+v['n']+'.jpg' for v in json.load(open('$2'))))")); k=0
while (( $#l )); do ../.venv/bin/python -I ../pipeline/mosaic.py $1/sheet$k.jpg 2 $l[1,4]; l=($l[5,-1]); k=$((k+1)); done
