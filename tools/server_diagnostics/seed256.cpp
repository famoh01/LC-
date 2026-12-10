// Diagnostic adapter for the pinned upstream server's patched SEED-256 implementation.
// This reproduces the legacy wire format; it is not modern transport security.
#include <iostream>
#include <iterator>
#include <string>
#include <vector>
#include "SEED_256_KISA.h"
#include "MessageType.h"
int main(int argc, char** argv) {
    if (argc != 2) return 2;
    std::string mode(argv[1]);
    if (mode == "types") {
        std::cout << "MSG_LOGIN=" << MSG_LOGIN << "\nMSG_FAIL=" << MSG_FAIL
                  << "\nMSG_LOGINSERV_PLAYER=" << MSG_LOGINSERV_PLAYER
                  << "\nMSG_FAIL_LOGIN_SERVER=" << MSG_FAIL_LOGIN_SERVER
                  << "\nMSG_FAIL_LOGINSERV_WRONG_PASSWORD=" << MSG_FAIL_LOGINSERV_WRONG_PASSWORD << "\n";
        return 0;
    }
    if (mode != "encrypt" && mode != "decrypt") return 2;
    std::vector<unsigned char> bytes((std::istreambuf_iterator<char>(std::cin)), {});
    if (bytes.size() > 65536) return 3;
    DWORD roundKeys[48] = {};
    BYTE key[32];
    for (unsigned i=0; i<32; ++i) key[i] = static_cast<BYTE>(i);
    SeedRoundKey(roundKeys, key);
    for (size_t i=0; i + 16 <= bytes.size(); i+=16) {
        if (mode == "encrypt") SeedEncrypt(bytes.data()+i, roundKeys);
        else SeedDecrypt(bytes.data()+i, roundKeys);
    }
    std::cout.write(reinterpret_cast<const char*>(bytes.data()), bytes.size());
    return std::cout ? 0 : 4;
}
