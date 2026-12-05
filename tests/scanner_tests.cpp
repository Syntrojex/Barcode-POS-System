// Unit tests for the barcode decoder (pure C++, no camera): pictures are drawn in memory.
#include "decoder.h"
#include "product/Code128.h"

#include <cstdio>
#include <cstdlib>
#include <string>

static int failures = 0;
#define CHECK(c) do { if (!(c)) { std::printf("FAILED line %d: %s\n", __LINE__, #c); ++failures; } } while (0)

// Module pattern of a product barcode; `badChecksum` replaces the checksum symbol with a wrong one.
static std::string modulesFor(const std::string &digits, bool badChecksum = false)
{
    if (!badChecksum)
        return code128::modules(digits);
    std::string m;
    auto add = [&m](int value) {
        bool bar = true;
        for (const char *w = code128::widths(value); *w; ++w, bar = !bar) m += std::string(*w - '0', bar ? '1' : '0');
    };
    add(code128::kStartC);
    for (int i = 0; i < 6; i += 2) add((digits[i] - '0') * 10 + (digits[i + 1] - '0'));
    add((code128::checksum(digits) + 1) % 103); // wrong on purpose
    add(code128::kStop);
    return m;
}

// Draw the barcode `scale` pixels per module, with quiet zones, inside a larger picture.
static GrayImage draw(const std::string &digits, int scale, int margin, bool upsideDown = false, bool sideways = false,
                      int noise = 0, bool badChecksum = false, int inkSpread = 0)
{
    std::string m = modulesFor(digits, badChecksum);
    if (upsideDown) m.assign(m.rbegin(), m.rend());
    const int w = static_cast<int>(m.size()) * scale + 2 * margin, h = 120;
    GrayImage g;
    g.width = sideways ? h : w;
    g.height = sideways ? w : h;
    g.pixels.assign(static_cast<std::size_t>(g.width) * g.height, 235);
    std::srand(7);
    for (int x = 0; x < w; ++x)
    {
        auto isBar = [&](int px) {
            const int mi = (px - margin) / scale;
            return px >= margin && mi >= 0 && mi < static_cast<int>(m.size()) && m[static_cast<std::size_t>(mi)] == '1';
        };
        bool dark = isBar(x);
        for (int k = 1; k <= inkSpread && !dark; ++k) // printed bars that came out a little too thick
            dark = isBar(x - k);
        for (int y = 20; y < 100; ++y)
        {
            int v = dark ? 20 : 235;
            if (noise) v += std::rand() % (2 * noise + 1) - noise;
            v = v < 0 ? 0 : (v > 255 ? 255 : v);
            const int px = sideways ? y : x, py = sideways ? x : y;
            g.pixels[static_cast<std::size_t>(py) * g.width + px] = static_cast<std::uint8_t>(v);
        }
    }
    return g;
}

int main()
{
    Decoder d;
    std::string out;

    // ---- the Code 128 table and rules
    for (int v = 0; v < 106; ++v)
    {
        int sum = 0;
        for (const char *w = code128::widths(v); *w; ++w) sum += *w - '0';
        CHECK(sum == 11 && code128::valueOf(code128::widths(v)) == v); // every symbol is 11 modules, all different
    }
    CHECK(std::string(code128::widths(code128::kStartC)) == "211232");
    CHECK(code128::checksum("110102") == (105 + 1 * 11 + 2 * 1 + 3 * 2) % 103); // = 21
    CHECK(code128::modules("110102").size() == 68);                             // 5 symbols x 11 + stop 13
    CHECK(code128::isProductBarcode("110102") && code128::isProductBarcode("999999"));
    CHECK(!code128::isProductBarcode("012345"));   // first digit cannot be 0
    CHECK(!code128::isProductBarcode("12345") && !code128::isProductBarcode("1234567") && !code128::isProductBarcode("12a456"));
    CHECK(code128::modules("012345").empty());

    // ---- reading drawn barcodes
    for (const char *code : {"110102", "100001", "999999", "405060", "730000", "111111"})
    {
        CHECK(d.decodeCropping(draw(code, 3, 30), out) && out == code);
        CHECK(d.decodeCropping(draw(code, 2, 40), out) && out == code);
        CHECK(d.decodeCropping(draw(code, 5, 30), out) && out == code);
        CHECK(d.decodeCropping(draw(code, 3, 30, true), out) && out == code);        // upside down
        CHECK(d.decodeCropping(draw(code, 3, 30, false, true), out) && out == code); // sideways
        CHECK(d.decodeCropping(draw(code, 4, 30, false, false, 18), out) && out == code); // camera noise
        CHECK(d.decodeCropping(draw(code, 4, 30, false, false, 0, false, 1), out) && out == code); // thick bars
    }
    // barcode only in the lower part of the picture: found when the aiming line is moved onto it
    {
        GrayImage g = draw("110102", 3, 30);
        for (int y = 0; y < 60; ++y)                       // blank out the top half of the bars
            for (int x = 0; x < g.width; ++x) g.pixels[static_cast<std::size_t>(y) * g.width + x] = 235;
        CHECK(d.decodeCropping(g, out, 0.8) && out == "110102");
    }
    // wrong Code 128 checksum: not accepted, but reported
    CHECK(!d.decodeCropping(draw("110102", 3, 30, false, false, 0, true), out));
    CHECK(d.isBadCheck());
    // blank picture
    GrayImage blank; blank.width = 200; blank.height = 100; blank.pixels.assign(20000, 200);
    CHECK(!d.decodeCropping(blank, out));
    CHECK(!d.decodeCropping(GrayImage{}, out));

    if (failures) { std::printf("%d scanner test(s) FAILED\n", failures); return 1; }
    std::printf("scanner tests OK\n");
    return 0;
}
