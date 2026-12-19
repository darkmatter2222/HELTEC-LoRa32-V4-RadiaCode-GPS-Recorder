#pragma once
#include <stdint.h>
#include <stddef.h>
namespace tailnet_policy {
// Numeric tailnet peers only. No DNS lookup or fallback to ordinary Wi-Fi.
inline bool peer(const char* s, uint32_t& out) {
    if (!s) return false;
    uint32_t ip=0;
    for(int i=0;i<4;++i) {
        unsigned n=0,digits=0;
        while(*s>='0' && *s<='9') {n=n*10+unsigned(*s++-'0');if(++digits>3 || n>255)return false;}
        if(!digits || (i<3 ? *s++!='.' : *s!='\0'))return false;
        ip=(ip<<8)|n;
    }
    if((ip&0xffc00000U)!=0x64400000U)return false;
    out=ip;return true;
}
}
