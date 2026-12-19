#include <initializer_list>
#include <unity.h>
#include "../../src/oled_frame.h"
#include "../../src/tailnet_policy.h"
void setUp(){}
void tearDown(){}
void frame_bounds(){
    struct Guarded{uint32_t a=0xabcddcba;oled::Frame f;uint32_t b=0x12345678;}g;
    g.f.pixel(-1,0,true);g.f.pixel(128,0,true);g.f.pixel(0,64,true);g.f.pixel(0,-1,true);
    TEST_ASSERT_EQUAL_HEX32(0xabcddcba,g.a);TEST_ASSERT_EQUAL_HEX32(0x12345678,g.b);
    for(auto b:g.f.bytes)TEST_ASSERT_EQUAL(0,b);
}
void frame_layout(){
    oled::Frame f;f.pixel(0,0,true);f.pixel(127,63,true);f.pixel(30,9,true);
    TEST_ASSERT_EQUAL(1,f.bytes[0]);TEST_ASSERT_EQUAL(128,f.bytes[1023]);TEST_ASSERT_EQUAL(2,f.bytes[158]);
    f.pixel(30,9,false);TEST_ASSERT_EQUAL(0,f.bytes[158]);f.clear();for(auto b:f.bytes)TEST_ASSERT_EQUAL(0,b);
}
void peer_boundaries(){
    uint32_t ip=0;TEST_ASSERT_TRUE(tailnet_policy::peer("100.64.0.0",ip));TEST_ASSERT_EQUAL_HEX32(0x64400000,ip);
    TEST_ASSERT_TRUE(tailnet_policy::peer("100.127.255.255",ip));
    for(auto s:{"100.63.255.255","100.128.0.0","192.168.1.1","8.8.8.8"})TEST_ASSERT_FALSE(tailnet_policy::peer(s,ip));
}
void malformed_peers(){
    uint32_t ip=42;
    for(auto s:{"","100.64.0","100.64.0.1.evil","100.64.0.256","100.64.0.1000","100.64..1","host.tailnet.ts.net","100.64.0.1:80"," 100.64.0.1","100.64.0.1/24"})TEST_ASSERT_FALSE(tailnet_policy::peer(s,ip));
    TEST_ASSERT_FALSE(tailnet_policy::peer(nullptr,ip));TEST_ASSERT_EQUAL(42,ip);
}
int main(){UNITY_BEGIN();RUN_TEST(frame_bounds);RUN_TEST(frame_layout);RUN_TEST(peer_boundaries);RUN_TEST(malformed_peers);return UNITY_END();}
