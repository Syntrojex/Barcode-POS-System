#pragma once
#include "GrayImage.h"
#include <string>
#include <vector>

// Reads a Code 128 product barcode (6 digits, character set C) from a grayscale picture. Pure C++17, no
// barcode library. Scans several horizontal lines, then several vertical lines (barcode held sideways),
// and accepts a barcode printed upside down.
class Decoder
{
public:
    // On success `code` is the 6-digit product barcode - the same key that Product.txt stores - and true
    // is returned. `lineFraction` (0..1) is the height of the aiming line: the rows around it are tried first.
    bool decodeCropping(const GrayImage &gray, std::string &code, double lineFraction = 0.5) const;
    // True when the last decode read a complete barcode whose Code 128 checksum was wrong.
    bool isBadCheck() const { return badChecksum; }

    // Estimated bounds in image pixels, reset at the start of each image decode.
    // Check valid before drawing the box and clip the bounds to the image if needed.
    struct Hit { double x0 = 0, y0 = 0, x1 = 0, y1 = 0; bool valid = false; };
    Hit lastHit() const { return hit_; }

    // Public so it can be unit-tested: the 37 stripe widths of one barcode (any unit, bar first) -> 6 digits.
    bool decodeRuns(const std::vector<double> &runs, std::string &code) const;

private:
    // measure every dark/light stripe along one line of pixels (sub-pixel edge positions)
    std::vector<double> lineRuns(const std::vector<float> &line, double &firstEdge) const;
    // 6 stripe widths -> the nearest Code 128 symbol value, or -1 if none is close enough
    static int readSymbol(const double *w);
    static bool isStop(const double *w);
    bool decodeOneWay(const std::vector<double> &runs, std::string &code) const;
    bool scanLines(const GrayImage &g, bool vertical, std::string &code, int preferredPercent) const;

    static constexpr int stripes = 37; // Start C + 3 digit pairs + checksum (6 stripes each) + Stop (7)
    mutable bool badChecksum = false;
    mutable Hit hit_;
};
