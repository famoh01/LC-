#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
แก้จุดที่ซอร์สอัปสตรีม (G_THAI) คอมไพล์ไม่ผ่าน — ทำงานระดับ byte เพื่อไม่ให้คอมเมนต์ภาษาเกาหลีเพี้ยน

ใช้แทน "git apply" ของแพตช์ เพราะไฟล์ต้นทางถูกอัปเดต/แปลง encoding บ่อย ทำให้ context ของแพตช์หลุด

    python client/fix_gthai_sources.py <path ของ cs>

แก้ 3 จุด:
  1) Engine/Contents/Base/UINoticeNew.cpp      : nHeight (ไม่มีในคลาส) -> SetHeight(...)
  2) Engine/Contents/function/TargetInfoNewUI.cpp : ย้าย int nPKState ออกนอก #ifdef NEW_CHAO_SYS
  3) Engine/Interface/UIManager.cpp            : เพิ่ม int nPKState ใน 2 บล็อก case CHARACTER

ทุกจุดตรวจก่อนแก้ ถ้าแก้ไปแล้วจะข้าม (รันซ้ำได้)
"""
import re
import sys
from pathlib import Path

SRC = "VSProjects/LC2018/Client/Sources.VS2019.DX9"


def fix_uinoticenew(data: bytes) -> bytes:
    """nHeight เป็นตัวแปร local ที่ไม่มีจริงในคลาส -> เรียก SetHeight() แทน"""
    if b"SetHeight( BTN_SIZE * 3 );" in data:
        return data
    return data.replace(b"nHeight = BTN_SIZE * 3;", b"SetHeight( BTN_SIZE * 3 );")


def fix_targetinfo(data: bytes) -> bytes:
    """ย้ายการประกาศ nPKState ขึ้นไปก่อน #ifdef NEW_CHAO_SYS (ฝั่ง #else ใช้งานตัวแปรนี้)"""
    pat = (
        rb"(#ifdef NEW_CHAO_SYS\r?\n)"
        rb"([ \t]*nColorIdx = 9;\r?\n)"
        rb"([ \t]*int nPKState = [^\r\n]*;\r?\n)"
    )
    m = re.search(pat, data)
    if not m:
        return data
    return data[: m.start()] + m.group(3) + m.group(1) + m.group(2) + data[m.end():]


def fix_uimanager(data: bytes) -> bytes:
    """เพิ่ม nPKState ในบล็อก case CHARACTER: ทั้ง 2 ที่ (RenderObjectNamePopup / RenderObjectIndexPopup)"""
    decl = b"int nPKState = pInfo->GetTargetPKState(eTARGET_REAL);"
    pat = re.compile(rb"(case CHARACTER:\r?\n[ \t]*\{\r?\n)(#ifdef NEW_CHAO_SYS\r?\n)")

    def repl(m):
        head, guard = m.group(1), m.group(2)
        if decl in data[max(0, m.start() - 400): m.end()]:
            return m.group(0)          # มีอยู่แล้ว
        return head + b"\t\t\t" + decl + b"\r\n" + guard

    return pat.sub(repl, data)


def fix_nksp_rc(data: bytes) -> bytes:
    """Nksp.rc อ้าง afxres.h (MFC) ซึ่งไม่ได้ติดตั้ง -> ใช้ winres.h ของ Windows SDK แทน"""
    if b'"afxres.h"' not in data:
        return data
    return data.replace(b'#include "afxres.h"', b'#include <winres.h>')



# ---------------------------------------------------------------------------
# [LC-COMPAT] แพตช์ให้ไคลเอนต์ "ทน" ชุดข้อมูล 4.8 GB ของผู้ใช้ ซึ่งสร้างจากบิลด์อื่น
#   - ไฟล์ .lod ไม่ผ่าน CFileSecure::DecodeFile -> เดิม return -1 แล้วเด้งไดอะล็อก/ปิดเกม
#   - ไฟล์ข้อความ Local\\<ประเทศ>\\String\\strClient*.lod บางทีไม่มี -> เดิม throw แล้ว abort 0xC0000409
#   - ไดอะล็อกของ Win32 ทำให้เกมค้างรอคนกด -> เปลี่ยนเป็นเขียนล็อกแล้วไปต่อ
# ---------------------------------------------------------------------------

def compat_filesecure(data: bytes) -> bytes:
    """ข้ามการตรวจ checksum ท้ายไฟล์ (ข้อมูลผู้ใช้ไม่ได้ฝัง checksum ของบิลด์นี้)"""
    old = b"return ( result == encryptNumber );"
    if old not in data:
        return data
    return data.replace(
        old,
        b"// [LC-COMPAT] accept any trailing value, the data set does not carry our checksum\r\n"
        b"\t( void ) result; ( void ) encryptNumber;\r\n"
        b"\treturn true;",
    )


def compat_stringdata(data: bytes) -> bytes:
    """LoadStringData: ถ้าไฟล์ไม่มีให้ข้าม (เดิม throw -> abort) + กันบัฟเฟอร์ล้น/ดัชนีเกิน"""
    if b"[LC-COMPAT] missing string table" in data:
        return data
    changed = False
    anchor = b"\tCTFileStream\tfsString;\r\n\tfsString.Open_t( fnString );\r\n"
    if anchor in data:
        data = data.replace(
            anchor,
            b"\tCTFileStream\tfsString;\r\n"
            b"\t// [LC-COMPAT] missing string table must not abort the client\r\n"
            b"\tLC_LOG( \"[stage] LoadStringData %s\", ( const char * ) fnString );\r\n"
            b"\tif( !FileExists( fnString ) ) { return; }\r\n"
            b"\tfsString.Open_t( fnString );\r\n",
        )
        changed = True
    if b"if( iLength > 1023 )" not in data:
        old = b"\t\t\tfsString.Read_t( szTemp, iLength );"
        if old in data:
            data = data.replace(
                old,
                b"\t\t\tif( iLength > 1023 ) { iLength = 1023; } // [LC-COMPAT] clamp\r\n"
                b"\t\t\tfsString.Read_t( szTemp, iLength );",
            )
            changed = True
    if b"iIndex >= 0 && iIndex <= iLastIndex" not in data:
        old = b"\t\t\tm_aStringData[iIndex] = szTemp;"
        if old in data:
            data = data.replace(
                old,
                b"\t\t\tif( iIndex >= 0 && iIndex <= iLastIndex ) { m_aStringData[iIndex] = szTemp; } // [LC-COMPAT] bounds",
            )
            changed = True
    return data if changed else data


def compat_worlddata(data: bytes) -> bytes:
    """ไฟล์ข้อมูลผิดรูปแบบต้องไม่ทำให้เกมปิดตัวเอง (Running = FALSE)"""
    old = b"\t\t\t\t_pGameState->Running() = FALSE;"
    if old not in data:
        return data
    return data.replace(old, b"\t\t\t\t/* [LC-COMPAT] keep running */")


def compat_stdh(data: bytes) -> bytes:
    """เปลี่ยนกล่องข้อความ Win32 ให้เขียนลง Bin\\lc-compat.log แล้วเล่นต่อ"""
    if b"[LC-COMPAT] message box" in data:
        return data
    addition = (
        b"\r\n// ---------------------------------------------------------------------------\r\n"
        b"// [LC-COMPAT] message box -> log file, so the client never blocks waiting for a click\r\n"
        b"#include <stdio.h>\r\n"
        b"template <class HT, class TT, class CT>\r\n"
        b"static int _lc_compat_messagebox( HT, TT text, CT caption, unsigned int )\r\n"
        b"{\r\n"
        b"\tFILE *fp = fopen( \"lc-compat.log\", \"a\" );\r\n"
        b"\tif( fp != NULL )\r\n"
        b"\t{\r\n"
        b"\t\tfprintf( fp, \"[dialog] %s | %s\\n\", ( const char * ) caption, ( const char * ) text );\r\n"
        b"\t\tfclose( fp );\r\n"
        b"\t}\r\n"
        b"\treturn 1;\r\n"
        b"}\r\n"
        b"#include <stdarg.h>\r\n"
        b"static void _lc_compat_log( const char *fmt, ... )\r\n"
        b"{\r\n"
        b"\tFILE *fp = fopen( \"lc-compat.log\", \"a\" );\r\n"
        b"\tif( fp == NULL ) { return; }\r\n"
        b"\tva_list ap; va_start( ap, fmt ); vfprintf( fp, fmt, ap ); va_end( ap );\r\n"
        b"\tfputc( '\\n', fp ); fclose( fp );\r\n"
        b"}\r\n"
        b"#define LC_LOG(...) _lc_compat_log(__VA_ARGS__)\r\n"
        b"#define MessageBox _lc_compat_messagebox\r\n"
    )
    return data + addition


def compat_stage_log(data: bytes, prefix: bytes = b"void CWorld::") -> bytes:
    """เขียนบรรทัด stage ลง lc-compat.log ทุกครั้งที่เข้าฟังก์ชันโหลดข้อมูล"""
    if b"LC_LOG( \"[stage]" in data:
        return data
    out = bytearray()
    i = 0
    changed = False
    needle = prefix + b"load"
    while True:
        j = data.find(needle, i)
        if j < 0:
            out += data[i:]
            break
        # หา signature จนถึง ") {" แล้วแทรก log
        k = data.find(b")\r\n{", j)
        if k < 0 or k - j > 120:
            out += data[i:j + len(needle)]
            i = j + len(needle)
            continue
        end = k + 4
        name_end = data.find(b"(", j)
        name = data[j + len(prefix):name_end] if name_end > 0 else b"?"
        out += data[i:end]
        out += b'\r\n\tLC_LOG( "[stage] ' + name + b'" );'
        i = end
        changed = True
    return bytes(out) if changed else data


def compat_help_guards(data: bytes) -> bytes:
    """กัน header เพี้ยนของไฟล์ .dta/.lod: ตรวจจำนวน/ดัชนีก่อนใช้ + log ค่าจริง"""
    if b"[LC-COMPAT] help header" in data:
        return data
    changed = False

    # LoadHelp1Data: m_aHelp1Data
    old = (
        b"\tfsString >> iTotalCount;\r\n"
        b"\tfsString >> iLastIndex;\r\n"
        b"\tm_aHelp1Data.New( iLastIndex + 1 );"
    )
    new = (
        b"\tfsString >> iTotalCount;\r\n"
        b"\tfsString >> iLastIndex;\r\n"
        b"\tLC_LOG( \"[LC-COMPAT] help header total=%d last=%d\", ( int ) iTotalCount, ( int ) iLastIndex );\r\n"
        b"\tif( iTotalCount < 0 || iTotalCount > 100000 || iLastIndex < 0 || iLastIndex > 100000 )\r\n"
        b"\t{\r\n"
        b"\t\tLC_LOG( \"[LC-COMPAT] help header looks invalid, skipping this file\" );\r\n"
        b"\t\treturn;\r\n"
        b"\t}\r\n"
        b"\tm_aHelp1Data.New( iLastIndex + 1 );"
    )
    if old in data:
        data = data.replace(old, new, 1)
        changed = True

    old2 = b"\t\tfsString >> iIndex;\r\n\t\tm_aHelp1Data[iIndex].m_index = iIndex;"
    new2 = (
        b"\t\tfsString >> iIndex;\r\n"
        b"\t\tif( iIndex < 0 ) { iIndex = 0; }\r\n"
        b"\t\tif( iIndex >= m_aHelp1Data.Count() ) { iIndex = m_aHelp1Data.Count() - 1; }\r\n"
        b"\t\tm_aHelp1Data[iIndex].m_index = iIndex;"
    )
    if old2 in data:
        data = data.replace(old2, new2, 1)
        changed = True

    # LoadStringData: m_aStringData
    old3 = (
        b"\tfsString >> iTotalCount;\r\n"
        b"\tfsString >> iLastIndex;\r\n"
        b"\tm_aStringData.New( iLastIndex + 1 );"
    )
    new3 = (
        b"\tfsString >> iTotalCount;\r\n"
        b"\tfsString >> iLastIndex;\r\n"
        b"\tLC_LOG( \"[LC-COMPAT] string header total=%d last=%d\", ( int ) iTotalCount, ( int ) iLastIndex );\r\n"
        b"\tif( iTotalCount < 0 || iTotalCount > 100000 || iLastIndex < 0 || iLastIndex > 100000 )\r\n"
        b"\t{\r\n"
        b"\t\tLC_LOG( \"[LC-COMPAT] string header looks invalid, skipping this file\" );\r\n"
        b"\t\treturn;\r\n"
        b"\t}\r\n"
        b"\tm_aStringData.New( iLastIndex + 1 );"
    )
    if old3 in data:
        data = data.replace(old3, new3, 1)
        changed = True

    return data if changed else data


def compat_static_array(data: bytes) -> bytes:
    """กัน array ล้น: ดัชนีที่อ่านจากไฟล์ต่างรุ่นทำให้เขียน/อ่านนอกขอบเขต -> access violation"""
    if b"[LC-COMPAT] clamp" in data and b"sa_Count<=0" in data:
        return data
    changed = False

    old = (
        b"  inline Type &operator[](INDEX iObject)\r\n"
        b"  {\r\n"
        b"    ASSERT(this!=NULL);\r\n"
        b"    ASSERT(iObject>=0 && iObject<sa_Count);     // check bounds\r\n"
        b"    return sa_Array[iObject];\r\n"
        b"  }"
    )
    new = (
        b"  inline Type &operator[](INDEX iObject)\r\n"
        b"  {\r\n"
        b"    ASSERT(this!=NULL);\r\n"
        b"    // [LC-COMPAT] clamp instead of trusting an index that came from a foreign data file\r\n"
        b"    if( sa_Count<=0 || sa_Array==NULL ) { static char saDummy[ sizeof(Type) ? sizeof(Type) : 1 ] = {0}; return *( ( Type * ) ( void * ) saDummy ); }\r\n"
        b"    if( iObject<0 ) { iObject = 0; }\r\n"
        b"    if( iObject>=sa_Count ) { iObject = sa_Count-1; }\r\n"
        b"    return sa_Array[iObject];\r\n"
        b"  }"
    )
    if old in data:
        data = data.replace(old, new, 1)
        changed = True

    old_c = (
        b"  inline const Type &operator[](INDEX iObject) const\r\n"
        b"  {\r\n"
        b"    ASSERT(this!=NULL);\r\n"
        b"    ASSERT(iObject>=0 && iObject<sa_Count);     // check bounds\r\n"
        b"    return sa_Array[iObject];\r\n"
        b"  }"
    )
    new_c = (
        b"  inline const Type &operator[](INDEX iObject) const\r\n"
        b"  {\r\n"
        b"    ASSERT(this!=NULL);\r\n"
        b"    if( sa_Count<=0 || sa_Array==NULL ) { static char saDummy[ sizeof(Type) ? sizeof(Type) : 1 ] = {0}; return *( ( Type * ) ( void * ) saDummy ); }\r\n"
        b"    if( iObject<0 ) { iObject = 0; }\r\n"
        b"    if( iObject>=sa_Count ) { iObject = sa_Count-1; }\r\n"
        b"    return sa_Array[iObject];\r\n"
        b"  }"
    )
    if old_c in data:
        data = data.replace(old_c, new_c, 1)
        changed = True

    old_new = (
        b"  ASSERT(sa_Count==0 && sa_Array==NULL);\r\n"
        b"  sa_Count = iCount;\r\n"
        b"  sa_Array = new Type[iCount+1]; //( +1 for cache-prefetch opt)"
    )
    if old_new not in data:
        old_new = (
            b"  ASSERT(sa_Count==0 && sa_Array==NULL);\r\n"
            b"  sa_Count = iCount;\r\n"
            b"  sa_Array = new Type[iCount+1]; //(+1 for cache-prefetch opt)"
        )
    new_new = (
        b"  ASSERT(sa_Count==0 && sa_Array==NULL);\r\n"
        b"  // [LC-COMPAT] never allocate for a nonsense count\r\n"
        b"  if( iCount<0 ) { iCount = 0; }\r\n"
        b"  if( iCount>2000000 ) { iCount = 2000000; }\r\n"
        b"  sa_Count = iCount;\r\n"
        b"  sa_Array = new Type[iCount+1]; //(+1 for cache-prefetch opt)"
    )
    if old_new in data:
        data = data.replace(old_new, new_new, 1)
        changed = True

    return data if changed else data

TARGETS = [
    (SRC + "/Engine/Contents/Base/UINoticeNew.cpp", fix_uinoticenew),
    (SRC + "/Engine/Contents/function/TargetInfoNewUI.cpp", fix_targetinfo),
    (SRC + "/Engine/Interface/UIManager.cpp", fix_uimanager),
    (SRC + "/Nksp/Nksp.rc", fix_nksp_rc),
    # [LC-COMPAT] ทำให้ไคลเอนต์ทนชุดข้อมูลของผู้ใช้ (ต้องมาก่อน build)
    (SRC + "/Engine/Secure/FileSecure.cpp", compat_filesecure),
    (SRC + "/Engine/Interface/UIManager.cpp", compat_stringdata),
    (SRC + "/Engine/Interface/UIManager.cpp", compat_help_guards),
    (SRC + "/Engine/World/WorldData.cpp", compat_worlddata),
    (SRC + "/Engine/World/WorldData.cpp", compat_stage_log),
    (SRC + "/Engine/Templates/StaticArray.h", compat_static_array),
    (SRC + "/Engine/Templates/StaticArray.cpp", compat_static_array),
    (SRC + "/Engine/StdH.h", compat_stdh),
]


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    if len(sys.argv) < 2:
        print("usage: python client/fix_gthai_sources.py <cs path>")
        return 2
    root = Path(sys.argv[1])
    if not root.is_dir():
        print(f"[fix] missing directory: {root}")
        return 2

    missing = 0
    changed = 0
    for rel, fn in TARGETS:
        p = root / rel
        if not p.is_file():
            print(f"[fix] missing file: {rel}")
            missing += 1
            continue
        before = p.read_bytes()
        after = fn(before)
        if after != before:
            p.write_bytes(after)
            changed += 1
            print(f"[fix] patched: {rel}")
        else:
            print(f"[fix] unchanged (already ok): {rel}")

    print(f"[fix] summary: patched={changed} missing={missing}")
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
