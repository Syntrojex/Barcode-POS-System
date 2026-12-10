#include "decoder.h"
#include "product/Code128.h"

#include <algorithm>
#include <cmath>

std::vector<double> Decoder::lineRuns(const std::vector<float> &line, double &firstEdge) const
{
    firstEdge = 0;
    if (line.size() < 3)
        return {};
    const auto mm = std::minmax_element(line.begin(), line.end());
    if (*mm.second - *mm.first < 25.0f) // flat picture: no bars here
        return {};
    const float T = (*mm.first + *mm.second) / 2.0f;
    std::vector<double> edges;
    for (std::size_t i = 0; i + 1 < line.size(); ++i)
    {
        const float a = line[i], b = line[i + 1];
        // Interpolate the threshold crossing between neighboring pixels to estimate the edge.
        if ((a < T) != (b < T))
            edges.push_back(static_cast<double>(i) + (T - a) / (b - a));
    }
    if (edges.size() < 2)
        return {};
    firstEdge = edges.front();
    std::vector<double> runs;
    for (std::size_t j = 0; j + 1 < edges.size(); ++j)
        runs.push_back(edges[j + 1] - edges[j]);
    return runs;
}

// Scales the 6 measured widths so they add up to 11 modules, then picks the symbol whose widths are
// closest (smallest squared difference). Too far from every symbol = not a Code 128 symbol.
int Decoder::readSymbol(const double *w)
{
    double total = 0;
    for (int i = 0; i < 6; ++i)
        total += w[i];
    if (total <= 0)
        return -1;
    double scaled[6];
    for (int i = 0; i < 6; ++i)
        scaled[i] = w[i] * code128::kSymbolModules / total;

    int best = -1;
    double bestError = 1e9;
    for (int v = 0; v <= code128::kStartC; ++v)
    {
        const char *pattern = code128::widths(v);
        double error = 0;
        for (int i = 0; i < 6; ++i)
        {
            const double d = scaled[i] - (pattern[i] - '0');
            error += d * d;
        }
        if (error < bestError)
        {
            bestError = error;
            best = v;
        }
    }
    return bestError < 1.2 ? best : -1; // about half a module off on a few stripes is still accepted
}

bool Decoder::isStop(const double *w)
{
    double total = 0;
    for (int i = 0; i < 7; ++i)
        total += w[i];
    if (total <= 0)
        return false;
    const char *pattern = code128::widths(code128::kStop); // "2331112"
    double error = 0;
    for (int i = 0; i < 7; ++i)
    {
        const double d = w[i] * code128::kStopModules / total - (pattern[i] - '0');
        error += d * d;
    }
    return error < 1.4;
}

bool Decoder::decodeOneWay(const std::vector<double> &runs, std::string &code) const
{
    if (runs.size() != static_cast<std::size_t>(stripes))
        return false;
    int values[5]; // Start C, pair 1, pair 2, pair 3, checksum
    for (int s = 0; s < 5; ++s)
    {
        values[s] = readSymbol(&runs[static_cast<std::size_t>(s) * 6]);
        if (values[s] < 0)
            return false;
    }
    if (values[0] != code128::kStartC || !isStop(&runs[30]))
        return false;
    std::string digits;
    for (int s = 1; s <= 3; ++s)
    {
        if (values[s] > 99) // set C data symbols are 00..99
            return false;
        digits += static_cast<char>('0' + values[s] / 10);
        digits += static_cast<char>('0' + values[s] % 10);
    }
    if (code128::checksum(digits) != values[4])
    {
        badChecksum = true; // a complete barcode, but a symbol was misread
        return false;
    }
    if (!code128::isProductBarcode(digits))
        return false;
    code = digits;
    badChecksum = false;
    return true;
}

bool Decoder::decodeRuns(const std::vector<double> &runs, std::string &code) const
{
    code.clear();
    if (decodeOneWay(runs, code))
        return true;
    const std::vector<double> reversed(runs.rbegin(), runs.rend()); // barcode upside down
    return decodeOneWay(reversed, code);
}

// Average a thin band of lines (tolerates slightly tilted bars), pad with white, find the runs.
bool Decoder::scanLines(const GrayImage &g, bool vertical, std::string &code, int preferredPercent) const
{
    const int across = vertical ? g.height : g.width; // length of the scan line
    const int lines = vertical ? g.width : g.height;  // how many lines are available
    constexpr int pad = 12;
    std::vector<int> order{preferredPercent, preferredPercent - 4, preferredPercent + 4, preferredPercent - 8,
                           preferredPercent + 8, 50, 40, 60, 30, 70, 20, 80, 10, 90};
    for (int percent : order)
    {
        if (percent < 2 || percent > 98)
            continue;
        const int centre = lines * percent / 100;
        const int from = std::max(0, centre - 3), to = std::min(lines, centre + 4);
        if (to <= from)
            continue;
        std::vector<float> line(static_cast<std::size_t>(across) + 2 * pad, 255.0f);
        for (int i = 0; i < across; ++i)
        {
            float sum = 0;
            for (int k = from; k < to; ++k)
                sum += vertical ? g.at(k, i) : g.at(i, k);
            line[static_cast<std::size_t>(i) + pad] = sum / static_cast<float>(to - from);
        }
        // light smoothing against camera noise
        std::vector<float> smooth(line);
        for (std::size_t i = 1; i + 1 < line.size(); ++i)
            smooth[i] = (line[i - 1] + 2 * line[i] + line[i + 1]) / 4.0f;

        double firstEdge = 0;
        const auto runs = lineRuns(smooth, firstEdge);
        // runs[0] is dark (the line starts on white padding); other dark objects may share the line,
        // so every dark stripe is tried as the first bar of the barcode
        for (std::size_t start = 0; start + stripes <= runs.size(); start += 2)
        {
            const std::vector<double> candidate(runs.begin() + static_cast<long>(start),
                                                runs.begin() + static_cast<long>(start) + stripes);
            if (decodeRuns(candidate, code))
            {
                double before = 0, len = 0;
                for (std::size_t k = 0; k < start; ++k) before += runs[k];
                for (double r : candidate) len += r;
                // Remove the synthetic padding to recover positions in the original image.
                const double a = firstEdge + before - pad, b = a + len; // along the scan line
                const double mid = (from + to) / 2.0, half = len * 0.25; // box height ~ barcode aspect
                hit_.valid = true;
                if (vertical) { hit_.x0 = mid - half; hit_.x1 = mid + half; hit_.y0 = a; hit_.y1 = b; }
                else { hit_.x0 = a; hit_.x1 = b; hit_.y0 = mid - half; hit_.y1 = mid + half; }
                return true;
            }
        }
    }
    return false;
}

bool Decoder::decodeCropping(const GrayImage &gray, std::string &code, double lineFraction) const
{
    code.clear();
    badChecksum = false;
    hit_ = Hit{};
    if (gray.empty())
        return false;
    bool badCheck = false;
    for (bool vertical : {false, true})
    {
        if (scanLines(gray, vertical, code, vertical ? 50 : static_cast<int>(lineFraction * 100.0 + 0.5)))
            return true;
        badCheck = badCheck || badChecksum;
    }
    badChecksum = badCheck;
    return false;
}
