#!/bin/zsh
# rebuild houses and scene, then render: run.sh <out dir> <width> <samples> [camera ...]
cd ${0:h}; B=/Applications/Blender.app/Contents/MacOS/Blender; P=${PWD:h}
$B -b --factory-startup -P 02_build.py -- $P houses.blend > /tmp/b2.log 2>&1 && $B -b --factory-startup -P 04_scene.py -- $P krachtstrasse.blend > /tmp/b4.log 2>&1
grep -h -A8 Traceback /tmp/b2.log /tmp/b4.log
$B -b krachtstrasse.blend -P 05_render.py -- "$@" 2>&1 | grep -E 'RENDERED|rror'
