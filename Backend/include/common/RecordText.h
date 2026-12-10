#pragma once

#include <string>
#include <vector>

// Small helpers for the '#'-terminated text records used by Order.txt, OrderDetail.txt and Bill.txt.
// One place for the file rules, so every module reads and writes them the same way (reusability).
//   record  = field ' ' field ' ' ... ' ' '#'
// Text fields normalize whitespace to spaces on a round trip and escape literal underscores.
// (the same encoding the Order module uses, so names look identical in every file).
namespace barcodehub::common {

std::string encodeField(const std::string& text);
// Clears out before decoding. An invalid escape can leave a partially decoded value.
bool decodeField(const std::string& token, std::string& out);

// Splits one record line into its fields. False when the line does not end with '#'.
bool splitRecord(const std::string& rawLine, std::vector<std::string>& tokens);

bool parseNumber(const std::string& token, double& value);   // whole token, finite numbers only
std::string formatMoney(double value);                        // 2 decimals, '.' always
std::string formatQuantity(double value);                     // 3 decimals, trailing zeros removed
// After scaling to minor units, halfway cases round away from zero.
double roundMoney(double value);                              // to 2 decimals

// Each call samples local time independently. Reads across midnight can belong to different days.
std::string currentDate();                                    // YYYY-MM-DD, local time
std::string currentTime();                                    // HH:MM:SS, local time

} // namespace barcodehub::common
