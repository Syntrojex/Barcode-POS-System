#pragma once
// Draws Code 128 product barcodes (bars + digits) with QPainter - own code, no barcode library.
// Used to preview a barcode in the product editor, for the printed label sheet, and to write the
// data/barcodes/<code>.png file that Product.txt points to. The bar patterns come from the back end
// (Backend/include/product/Code128.h), so drawing and reading use the same table.
#include <QImage>
#include <QString>

namespace BarcodeArt
{
    // "110102" -> the 68-module pattern ('1' = bar) of Start C, 11, 01, 02, checksum, Stop.
    // Empty if `code` is not a product barcode (6 digits, first digit not 0).
    QString modules(const QString &code);
    // 6-digit product barcode from the Category Id (2 digits, 10-99) and the item serial (1-9999).
    QString makeCode(const QString &categoryId, int serial);
    // White background, black bars, the digits underneath.
    QImage render(const QString &code, int moduleWidth = 3, int barHeight = 100, bool withDigits = true);
    bool savePng(const QString &code, const QString &path, QString *error = nullptr);
}
