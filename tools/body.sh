#!/bin/bash
# drape both garments and preview the whole man: tools/body.sh out_prefix
cd "$(dirname "$0")/../art"; B=/Applications/Blender.app/Contents/MacOS/Blender; g='DONE|done|Error|line [0-9]|hems|hairs|built'
($B -b -P cloth.py -- tee 2>&1 | grep -E "$g") & ($B -b -P cloth.py -- pants 2>&1 | grep -E "$g") & wait
$B -b -P char.py -- preview "$1" 2>&1 | grep -E "$g"
