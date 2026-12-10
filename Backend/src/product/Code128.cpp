#include "Code128.h"

namespace code128
{
    // The 107 Code 128 symbols as bar/space widths (values 0..102 = data, 103-105 = Start A/B/C, 106 = Stop).
    static const char *const kWidths[107] = {
        "212222", "222122", "222221", "121223", "121322", "131222", "122213", "122312", "132212", "221213",
        "221312", "231212", "112232", "122132", "122231", "113222", "123122", "123221", "223211", "221132",
        "221231", "213212", "223112", "312131", "311222", "321122", "321221", "312212", "322112", "322211",
        "212123", "212321", "232121", "111323", "131123", "131321", "112313", "132113", "132311", "211313",
        "231113", "231311", "112133", "112331", "132131", "113123", "113321", "133121", "313121", "211331",
        "231131", "213113", "213311", "213131", "311123", "311321", "331121", "312113", "312311", "332111",
        "314111", "221411", "431111", "111224", "111422", "121124", "121421", "141122", "141221", "112214",
        "112412", "122114", "122411", "142112", "142211", "241211", "221114", "413111", "241112", "134111",
        "111242", "121142", "121241", "114212", "124112", "124211", "411212", "421112", "421211", "212141",
        "214121", "412121", "111143", "111341", "131141", "114113", "114311", "411113", "411311", "113141",
        "114131", "311141", "411131", "211412", "211214", "211232", "2331112"};

    const char *widths(int value)
    {
        if (value < 0 || value > 106)
            return "";
        return kWidths[value];
    }

    bool isProductBarcode(const std::string &code)
    {
        if ((int)code.size() != kDigits)
            return false;
        for (int i = 0; i < kDigits; i++)
            if (code[i] < '0' || code[i] > '9')
                return false;
        return code[0] != '0';
    }

    int checksum(const std::string &digits)
    {
        int sum = kStartC; // the start symbol counts with weight 1
        int position = 1;
        for (int i = 0; i + 1 < (int)digits.size(); i += 2)
        {
            const int pair = (digits[i] - '0') * 10 + (digits[i + 1] - '0'); // "01" -> 1, "02" -> 2
            sum += position * pair;
            position++;
        }
        return sum % 103;
    }

    // Appends one symbol to the module string: widths "211232" -> "11" "0" "1" "00" "1" "000".
    static void appendSymbol(std::string &out, int value)
    {
        const char *w = widths(value);
        bool bar = true;
        for (int i = 0; w[i] != '\0'; i++)
        {
            out += std::string(w[i] - '0', bar ? '1' : '0');
            bar = !bar;
        }
    }

    // Return the symbol modules only. The renderer supplies the surrounding quiet zones.
    std::string modules(const std::string &code)
    {
        if (!isProductBarcode(code))
            return "";
        std::string out;
        appendSymbol(out, kStartC);
        for (int i = 0; i < kDigits; i += 2)
            appendSymbol(out, (code[i] - '0') * 10 + (code[i + 1] - '0'));
        appendSymbol(out, checksum(code));
        appendSymbol(out, kStop);
        return out; // 5 symbols x 11 + stop 13 = 68 modules
    }

    int valueOf(const std::string &sixWidths)
    {
        for (int v = 0; v < 106; v++) // the stop pattern (7 widths) is checked separately
            if (sixWidths == kWidths[v])
                return v;
        return -1;
    }
}
