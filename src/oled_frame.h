#pragma once
#include <stdint.h>
#include <string.h>
namespace oled {
constexpr int Width = 128, Height = 64;
struct Frame {
    uint8_t bytes[Width * Height / 8]{};
    void clear() { memset(bytes, 0, sizeof(bytes)); }
    void pixel(int x, int y, bool on) {
        if (x < 0 || y < 0 || x >= Width || y >= Height) return;
        uint8_t& value = bytes[x + (y / 8) * Width];
        const uint8_t mask = uint8_t(1u << (y & 7));
        if (on) value |= mask; else value &= uint8_t(~mask);
    }
};
}
