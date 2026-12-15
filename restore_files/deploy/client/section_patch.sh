# =====================================================================================
say "7c/9 แพตช์ไคลเอนต์อัตโนมัติ (ผู้เล่นกดเปิด Launcher แล้วได้ไฟล์ใหม่เอง)"
# ทุกโฟลเดอร์ใน $R/client_patches/<ชื่อ>/ (ข้างในเหมือนโฟลเดอร์เกม: Data/ Local/ ...) จะถูกทำเป็นแพตช์ถัดไป
# ครั้งเดียวต่อชื่อ (จำไว้ใน $BASE/.client_patches_done) — แก้ครั้งต่อไปแค่เพิ่มโฟลเดอร์ใหม่แล้วรัน install.sh ซ้ำ
CP=$R/client_patches; PDONE=$BASE/.client_patches_done; mkdir -p "$CP"; touch "$PDONE"
emb_patch() { # <ชื่อ> : แตกแพตช์ที่ฝังในสคริปต์นี้ (base64 zip จาก stdin)
  [ -d "$CP/$1" ] && { cat >/dev/null; return 0; }
  base64 -d > "$T/p.zip" && mkdir -p "$CP/$1" && unzip -q -o "$T/p.zip" -d "$CP/$1" && rm -f "$T/p.zip"
}
@@EMBED_PATCHES@@
if [ -f "$R/patch_server_ng/patch_server.sh" ] && [ -d /srv/famhawaii/www/lc_updater/patches ]; then
  for d in "$CP"/*/; do
    [ -d "$d" ] || continue; n=$(basename "$d")
    grep -qxF "$n" "$PDONE" && continue
    bash "$R/patch_server_ng/patch_server.sh" new "$d" && echo "$n" >> "$PDONE" && echo "  + แพตช์ใหม่: $n"
  done
  echo "  แพตช์ล่าสุด: $(cat /srv/famhawaii/www/lc_updater/patches/version.txt)"
else
  warn "ยังไม่มีเซิร์ฟแพตช์ -> ข้าม (ใช้ไฟล์ทับมือ FamHawaii_Client_ALL แทน)"
fi

