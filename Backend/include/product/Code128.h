#pragma once
// Code128: the project's barcode symbology (own code, no barcode library).
//
// Product barcodes are 6 digits: Category Id (2 digits, 10-99) + item serial (4 digits), e.g. 110102.
// The first digit is never 0. They are drawn as Code 128 using character set C, where one symbol holds
// two digits:
//
//     quiet zone | Start C | 11 | 01 | 02 | checksum | Stop | quiet zone
//
// Every symbol is 3 bars and 3 spaces, 11 modules wide; Stop is 4 bars and 3 spaces, 13 modules wide.
// checksum = (105 + 1*v1 + 2*v2 + 3*v3) mod 103, where v1..v3 are the values of the digit pairs.
#include <string>

namespace code128
{
    constexpr int kStartC = 105;
    constexpr int kStop = 106;
    constexpr int kDigits = 6;          // digits in a product barcode
    constexpr int kSymbolModules = 11;  // width of one symbol
    constexpr int kStopModules = 13;    // width of the stop pattern
    constexpr int kQuietModules = 10;   // white margin on each side

    // Bar/space widths of symbol 0..106, e.g. "211232" for Start C (bar 2, space 1, bar 1, space 2, ...).
    const char *widths(int value);

    // True if `code` is a product barcode: exactly 6 digits and the first one is not 0.
    bool isProductBarcode(const std::string &code);

    // Checksum symbol value for a set-C code made of the given digits (even number of digits).
    int checksum(const std::string &digits);

    // Module pattern of the whole symbol without quiet zones: '1' = bar, '0' = space.
    // "110102" -> Start C, 11, 01, 02, checksum, Stop = 68 modules. Empty if `code` is not a product barcode.
    std::string modules(const std::string &code);

    // Maps six module widths to a symbol value from 0 through 105, or returns -1 for no match.
    // The stop symbol is checked separately because it has seven widths.
    int valueOf(const std::string &sixWidths);
}
