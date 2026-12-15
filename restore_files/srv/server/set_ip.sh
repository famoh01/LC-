#!/bin/bash
# ใช้เมื่อเล่นข้ามเครื่อง/LAN/VPS: ./set_ip.sh 192.168.1.50
# แก้ [Server] IP + EX_IP_* + [Connector_0] IP แต่เว้น [xxx DB] IP=127.0.0.1 ไว้เสมอ
set -euo pipefail
IP="${1:?usage: ./set_ip.sh <IP หรือ hostname>}"
cd "$(dirname "$0")"
python3 - "$IP" <<'PY'
import glob, re, sys
ip=sys.argv[1]
rt="ServerRelease"
for p in glob.glob(rt+"/**/newStobm.bin", recursive=True):
    raw=open(p,"rb").read().decode("latin-1"); out=[]; sec=""
    for line in raw.splitlines():
        s=line.strip()
        if s.startswith("[") and s.endswith("]"):
            sec=s[1:-1]; out.append(line); continue
        m=re.match(r'^\s*([A-Za-z_0-9]+)\s*=\s*(.*)$', line)
        if not m: out.append(line); continue
        k,v=m.group(1),m.group(2)
        if k=="IP" and not sec.endswith("DB"): v=ip
        elif k.startswith("EX_IP"): v=ip
        out.append(k+"="+v)
    open(p,"wb").write(("\n".join(out)+"\n").encode("latin-1"))
    print("patched",p)
PY
(cd client && ./make_sl_dta.py "$IP")
echo "แก้ IP เป็น $IP แล้ว — ก็อป client/sl.dta ไปวางข้าง Nksp.exe ด้วย"
