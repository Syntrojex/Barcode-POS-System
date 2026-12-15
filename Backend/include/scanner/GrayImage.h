#pragma once

#include <cstdint>
#include <vector>

struct GrayImage {
    int width = 0;
    int height = 0;
    std::vector<std::uint8_t> pixels; // width * height values, 0 = black, 255 = white

    bool empty() const { return width <= 0 || height <= 0 || pixels.size() != static_cast<std::size_t>(width) * height; }
    // The caller supplies coordinates inside a valid image.
    std::uint8_t at(int x, int y) const { return pixels[static_cast<std::size_t>(y) * width + x]; }
};
