#!/bin/bash
cd /home/user
J=$(curl -s https://www.transfr.me/api/transfers/mYDn3TcSqgr8)
url() { echo "$J" | python3 -c "import json,sys;d=json.load(sys.stdin);t=d.get('transfer',d);print([f['url'] for f in t['files'] if '$1' in f['name']][0])"; }
U1=$(url Playable); U2=$(url Complete)
echo "dl server"; curl -s -L -o /home/user/srv/P.zip "$U1"; ls -la /home/user/srv/P.zip
echo "dl client"; curl -s -L -o /home/user/cl/C.zip "$U2"; ls -la /home/user/cl/C.zip
echo DL_DONE
