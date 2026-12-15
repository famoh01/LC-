#!/bin/bash
for p in GameServer LoginServer Connector SubHelper Helper Messenger; do
  pkill -f "ServerRelease/.*/$p" 2>/dev/null || pkill -x "$p" 2>/dev/null || true
done
echo "หยุดเซิร์ฟเวอร์แล้ว"
