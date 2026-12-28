#!/bin/zsh
# one group: g.sh build <group> [ids] | g.sh look <group> <out prefix> <samples> <x,y,z,tx,ty,tz,lens> ... | g.sh web <group>
cd ${0:h}; B=/Applications/Blender.app/Contents/MacOS/Blender; P=${PWD:h}; k=$1; g=$2; shift 2; mkdir -p out ../web/public/models/b
F='BUILT|Error|Traceback|File "|objects|windows|ground plane|rror:|NOTE'
case $k in
build) $B -b --factory-startup -P build.py -- $P $g out/$g.blend "$@" 2>&1 | grep -E "$F";;
look) until mkdir /tmp/gpu.lock 2>/dev/null; do sleep 2; done; trap 'rmdir /tmp/gpu.lock' EXIT INT TERM; $B -b out/$g.blend -P look.py -- "$@" 2>&1 | grep -E "$F";;
web) $B -b --factory-startup -P build.py -- $P $g out/${g}_lite.blend lite "$@" 2>&1 | grep -E "$F"; $B -b out/${g}_lite.blend -P web.py -- $P/web/public/models/b/$g.glb 2>&1 | grep -E "$F"; ls -la ../web/public/models/b/$g.*;;
esac
