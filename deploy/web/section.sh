# =====================================================================================
say "7b/9 หน้าเว็บสมัครไอดี + แอดมิน (port 80)"
mkdir -p "$R/web"
cat > "$R/web/fh_web.py" <<'FH_WEB_PY'
@@FH_WEB_PY@@
FH_WEB_PY
grep -q '^FH_WEB_PORT=' "$ENV" || setenv FH_WEB_PORT 8090
grep -q '^FH_WEB_REG_PER_IP=' "$ENV" || setenv FH_WEB_REG_PER_IP 3
grep -q '^FH_WEB_SECRET=.\{16,\}' "$ENV" || setenv FH_WEB_SECRET "$(python3 -c 'import secrets;print(secrets.token_hex(24))')"
if ! grep -q '^FH_WEB_ADMIN_PASS=.\{8,\}' "$ENV"; then
  setenv FH_WEB_ADMIN_PASS "$(python3 -c 'import secrets;print(secrets.token_urlsafe(9))')"
fi
WEB_PASS=$(awk -F= '$1=="FH_WEB_ADMIN_PASS"{print $2}' "$ENV")
umask 077; printf 'รหัสหน้าแอดมิน (http://IP/admin): %s\n' "$WEB_PASS" > /root/famhawaii_admin_password.txt; umask 022
chown -R "$SVC_USER:$SVC_USER" "$R/web" "$ENV"; chmod 600 "$ENV"
cat > /etc/systemd/system/famhawaii-web.service <<UNIT
[Unit]
Description=Fam Hawaii register + admin web
After=network-online.target mariadb.service
Wants=mariadb.service

[Service]
User=$SVC_USER
WorkingDirectory=$R
ExecStart=/usr/bin/python3 $R/web/fh_web.py
Restart=always
RestartSec=3
NoNewPrivileges=yes
ProtectSystem=full
PrivateTmp=yes

[Install]
WantedBy=multi-user.target
UNIT
cat > /etc/nginx/sites-available/famhawaii-web <<'NGX'
limit_req_zone $binary_remote_addr zone=fhreg:10m rate=10r/m;
server {
    listen 80 default_server;
    listen [::]:80 default_server;
    server_name _;
    client_max_body_size 8k;
    location = /register { limit_req zone=fhreg burst=5 nodelay; proxy_pass http://127.0.0.1:8090; include /etc/nginx/fh_proxy.conf; }
    location = /admin/login { limit_req zone=fhreg burst=5 nodelay; proxy_pass http://127.0.0.1:8090; include /etc/nginx/fh_proxy.conf; }
    location / { proxy_pass http://127.0.0.1:8090; include /etc/nginx/fh_proxy.conf; }
}
NGX
printf 'proxy_set_header Host $host;\nproxy_set_header X-Real-IP $remote_addr;\nproxy_read_timeout 30s;\n' > /etc/nginx/fh_proxy.conf
if [ -L /etc/nginx/sites-enabled/default ] && ! grep -q '8080\|lc_updater' /etc/nginx/sites-enabled/default; then
  rm -f /etc/nginx/sites-enabled/default        # หน้า Welcome ของ nginx (ใช้พอร์ต 80 ซ้ำ)
fi
ln -sf /etc/nginx/sites-available/famhawaii-web /etc/nginx/sites-enabled/famhawaii-web
cat > /usr/local/sbin/famhawaii-webpass <<WP
#!/usr/bin/env bash
# เปลี่ยนรหัสหน้าแอดมิน:  sudo famhawaii-webpass <รหัสใหม่ อย่างน้อย 8 ตัว>
set -euo pipefail
p=\${1:-}; [[ "\$p" =~ ^[A-Za-z0-9_.@#%+=-]{8,64}$ ]] || { echo "ใช้: sudo famhawaii-webpass <รหัสใหม่ 8 ตัวขึ้นไป (A-Z a-z 0-9 _ . @ # % + = -)>"; exit 1; }
sed -i "s|^FH_WEB_ADMIN_PASS=.*|FH_WEB_ADMIN_PASS=\$p|" "$ENV"
umask 077; printf 'รหัสหน้าแอดมิน (http://IP/admin): %s\n' "\$p" > /root/famhawaii_admin_password.txt
systemctl restart famhawaii-web && echo "เปลี่ยนรหัสแอดมินแล้ว"
WP
chmod 700 /usr/local/sbin/famhawaii-webpass
systemctl daemon-reload
systemctl enable famhawaii-web.service >/dev/null 2>&1
systemctl restart famhawaii-web.service || warn "เปิดหน้าเว็บไม่สำเร็จ ดู: journalctl -u famhawaii-web -n 50"
if nginx -t >/dev/null 2>&1; then systemctl reload nginx || systemctl restart nginx; else warn "nginx config ผิด: nginx -t"; fi

