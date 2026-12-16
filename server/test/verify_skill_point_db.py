#!/usr/bin/env python3
"""ทดสอบจริงบนฐานข้อมูล: ค่า 50,000 SP (500,000,000 หน่วย) เขียนลง t_characters ได้จริงหรือไม่

รันบน CI (ubuntu) ที่มี MariaDB + ฐานข้อมูลที่ import จาก release th2018-server-playable-v1
- ตรวจชนิดคอลัมน์ a_skill_point
- INSERT แถวทดสอบด้วยค่าที่แพตช์ 0016 ส่งลงไป (500000000) และค่าเดิม (250000)
- อ่านค่ากลับ + SHOW WARNINGS เพื่อดูว่ามีการตัด/overflow หรือไม่
"""
import subprocess
import sys
import traceback

try:
    sys.stdout.reconfigure(line_buffering=True)
except Exception:
    pass

FAIL = []


def q(sql, db=None, allow_fail=False):
    cmd = ["sudo", "mysql", "-N", "-B"] + ([db] if db else []) + ["-e", sql]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        if allow_fail:
            return None, r.stderr.strip()
        print(f"SQL FAILED: {sql}\n{r.stderr}")
        sys.exit(1)
    rows = []
    for line in r.stdout.strip().splitlines():
        if line.strip():
            rows.append(line.split("\t"))
    return rows, r.stderr.strip()


def check(label, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'} | {label}{(' | ' + detail) if detail else ''}")
    if not ok:
        FAIL.append(label)


print("=" * 70)
print("ทดสอบ: สกิลพอยต์ 50,000 ของตัวละครใหม่")
print("=" * 70)

# ---------- 1. แพตช์ในรีโป ----------
src = open("server/patches/0016-tld-start-skill-points-50000.patch", encoding="utf-8", errors="replace").read()
check("แพตช์ 0016 มีอยู่ในรีโป", "bagicSkillPoint" in src)
check("แพตช์ตั้งค่าเป็น 50000 * 10000", "+		int bagicSkillPoint = 50000 * 10000;" in src)

# ---------- 2. หา schema ----------
rows, _ = q("select table_schema from information_schema.tables where table_name='t_characters' limit 1")
schema = rows[0][0]
print(f"schema = {schema}")

# ---------- 3. ชนิดคอลัมน์ ----------
rows, _ = q(
    "select column_name, column_type, is_nullable, coalesce(nullif(column_default,''),'@none'), coalesce(nullif(extra,''),'@none') "
    f"from information_schema.columns where table_schema='{schema}' "
    "and table_name='t_characters' order by ordinal_position"
)
meta = {r[0]: dict(type=r[1], nullable=r[2], default=r[3], extra=r[4]) for r in rows}
print(f"พบคอลัมน์ทั้งหมด {len(meta)} คอลัมน์: " + ", ".join(list(meta)[:12]))
if "a_skill_point" not in meta:
    print("FAIL | ไม่พบคอลัมน์ a_skill_point — คอลัมน์ที่มีคำว่า skill: " + str([c for c in meta if "skill" in c])); sys.exit(1)
print("คอลัมน์ a_skill_point =", meta["a_skill_point"]["type"])

ctype = meta["a_skill_point"]["type"].lower()
limit = 2147483647
if "bigint" in ctype:
    limit = 9223372036854775807
elif "smallint" in ctype:
    limit = 32767
elif "mediumint" in ctype:
    limit = 8388607
check("ค่า 500,000,000 ไม่เกินพิสัยของคอลัมน์", 500000000 <= limit,
      f"{ctype} (สูงสุด {limit:,}) -> รองรับได้ถึง {limit // 10000:,} SP")

# ---------- 4. INSERT แถวทดสอบ ----------
INT = {"tinyint", "smallint", "mediumint", "int", "bigint"}
TXT = {"varchar", "char", "text", "tinytext", "mediumtext", "longtext"}
TIME = {"datetime", "timestamp", "date", "time"}


def build_insert(sp_value, name):
    cols, vals = [], []
    for col, m in meta.items():
        if "auto_increment" in m["extra"]:
            continue
        if col == "a_skill_point":
            cols.append(col); vals.append(str(sp_value)); continue
        if col in ("a_name", "a_nick"):
            cols.append(col); vals.append(f"'{name}'"); continue
        if m["nullable"] == "YES" or m["default"] not in ("", "@none"):
            continue  # ปล่อยให้ใช้ค่า default
        t = m["type"].lower().split("(")[0]
        if t in INT:
            v = "0"
        elif t in TXT:
            v = "'x'"
        elif t in TIME:
            v = "now()"
        else:
            v = "'0'"
        cols.append(col); vals.append(v)
    return f"INSERT INTO t_characters ({', '.join(cols)}) VALUES ({', '.join(vals)})"


for sp, name, label in ((250000, "sp_old", "ค่าเดิม 25 SP"), (500000000, "sp_new", "ค่าใหม่ 50,000 SP")):
    q(f"DELETE FROM t_characters WHERE a_name='{name}'", schema, allow_fail=True)
    stmt = build_insert(sp, name)
    out, err = q(stmt + "; SHOW WARNINGS;", schema, allow_fail=True)
    if out is None:
        check(f"INSERT {label}", False, err.replace("\n", " ")[:200])
        continue
    warns = [w for w in out if w and w[0] not in ("", "Level")]
    check(f"INSERT {label} ไม่มี warning/truncation", len(warns) == 0)

rows, _ = q("select a_name, a_skill_point from t_characters where a_name in ('sp_old','sp_new') order by a_name", schema)
got = {r[0]: int(r[1]) for r in rows}
check("อ่านค่ากลับ: ตัวใหม่ = 500,000,000", got.get("sp_new") == 500000000, str(got.get("sp_new")))
check("อ่านค่ากลับ: ตัวเก่า = 250,000 (25 SP)", got.get("sp_old") == 250000, str(got.get("sp_old")))

# ---------- 5. ค่าที่ client จะแสดง ----------
show = got.get("sp_new", 0) // 10000
check("client หาร 10000 แล้วแสดง 50000", show == 50000, f"แสดง {show:,} SP")

# ---------- 6. เก็บกวาด ----------
q("DELETE FROM t_characters WHERE a_name in ('sp_old','sp_new')", schema, allow_fail=True)

print("=" * 70)
if FAIL:
    print(f"ผลรวม: FAIL {len(FAIL)} รายการ -> {FAIL}")
    sys.exit(1)
print("ผลรวม: PASS ทั้งหมด — ฐานข้อมูลรับค่า 500,000,000 ได้จริง และ client จะแสดง 50,000 SP")
