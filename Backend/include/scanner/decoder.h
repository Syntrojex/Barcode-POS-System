#pragma once
#include "GrayImage.h"
#include <string>
#include <vector>

class Decoder
{
public:
    bool decodeCropping(const GrayImage &gray, std::string &code, double lineFraction = 0.5) const;
    // True when the last decode read a complete barcode whose Code 128 checksum was wrong.
    bool isBadCheck() const { return badChecksum; }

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
