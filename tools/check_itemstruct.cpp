// tools/check_itemstruct.cpp
// ตรวจว่า sizeof(stItem) และ offset ของทุกฟิลด์ตรงกับที่ tools/make_itemall_lod.py ใช้
// (คอมไพล์ด้วย g++/cl จาก def_item.h จริงของไคลเอนต์)
//
//   g++ -std=c++11 -D__int64="long long" -Wno-invalid-offsetof \
//       -I<client>/Common/header check_itemstruct.cpp -o check_itemstruct
//
#include <cstdio>
#include <cstddef>

#include "def_item.h"

#define P(f) std::printf("%-22s %4zu\n", #f, (size_t)offsetof(stItem, f))

int main()
{
    std::printf("sizeof(stItem) = %zu\n", sizeof(stItem));
    std::printf("sizeof(stTbl_base) = %zu\n", sizeof(stTbl_base));
    std::printf("--- offsets ---\n");
    P(index);
    P(job);
    P(stack);
    P(fame);
    P(level);
    P(flag);
    P(wearing);
    P(type);
    P(subType);
    P(needItemIndex);
    P(needItemCount);
    P(needSSkillIndex);
    P(needSSkillCount);
    P(needSSkillIndex2);
    P(needSSkillCount2);
    P(textureID);
    P(textureRow);
    P(textureCol);
    P(num0);
    P(num1);
    P(num2);
    P(num3);
    P(price);
    P(set0);
    P(set4);
    P(fileSMC);
    P(efffectName);
    P(attackEffectName);
    P(damageEffectName);
    P(JewelOptionType);
    P(JewelOptionLevel);
    P(rareOptionType);
    P(rareOptionLevel);
    P(syndicate_type);
    P(syndicate_grade);
    P(fortuneIndex);
    P(castleWar);

    const bool ok =
        sizeof(stItem) == 449 &&
        offsetof(stItem, index) == 0 &&
        offsetof(stItem, job) == 4 &&
        offsetof(stItem, flag) == 20 &&
        offsetof(stItem, needItemIndex) == 40 &&
        offsetof(stItem, needItemCount) == 80 &&
        offsetof(stItem, price) == 164 &&
        offsetof(stItem, set0) == 168 &&
        offsetof(stItem, fileSMC) == 188 &&
        offsetof(stItem, efffectName) == 252 &&
        offsetof(stItem, attackEffectName) == 284 &&
        offsetof(stItem, damageEffectName) == 316 &&
        offsetof(stItem, JewelOptionType) == 348 &&
        offsetof(stItem, rareOptionType) == 356 &&
        offsetof(stItem, rareOptionLevel) == 396 &&
        offsetof(stItem, syndicate_type) == 436 &&
        offsetof(stItem, syndicate_grade) == 440 &&
        offsetof(stItem, fortuneIndex) == 444 &&
        offsetof(stItem, castleWar) == 448;

    std::printf("\n%s\n", ok ? "ABI OK: ตรงกับ layout ที่ใช้สร้าง ItemAll.lod"
                             : "ABI MISMATCH: layout ไม่ตรง");
    return ok ? 0 : 1;
}
