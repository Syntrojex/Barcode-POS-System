#include "BarcodeArt.h"
#include "product/Code128.h"
#include <QDir>
#include <QFileInfo>
#include <QFont>
#include <QPainter>

namespace BarcodeArt
{
    QString modules(const QString &code)
    {
        return QString::fromStdString(code128::modules(code.toStdString()));
    }

    QString makeCode(const QString &categoryId, int serial)
    {
        if (categoryId.size() != 2 || !categoryId[0].isDigit() || !categoryId[1].isDigit() || categoryId[0] == '0')
            return QString();
        if (serial < 1 || serial > 9999)
            return QString();
        return categoryId + QString::number(serial).rightJustified(4, '0'); // "11" + "0102" -> "110102"
    }

    QImage render(const QString &code, int moduleWidth, int barHeight, bool withDigits)
    {
        const QString m = modules(code);
        if (m.isEmpty())
            return QImage();
        const int quiet = moduleWidth * 10; // Code 128 needs at least 10 modules of white on each side
        const int digitsH = withDigits ? moduleWidth * 8 : 0;
        
        const int w = quiet * 2 + m.size() * moduleWidth;
        const int h = quiet / 2 + barHeight + digitsH + quiet / 2;
        QImage img(w, h, QImage::Format_RGB32);
        img.fill(Qt::white);
        QPainter p(&img);
        p.setPen(Qt::NoPen);
        p.setBrush(Qt::black);
        for (int i = 0; i < m.size(); ++i)
            if (m[i] == '1')
                p.drawRect(quiet + i * moduleWidth, quiet / 2, moduleWidth, barHeight);
        if (withDigits)
        {
            QFont f("Courier New");
            f.setStyleHint(QFont::Monospace);
            f.setPixelSize(moduleWidth * 6);
            p.setFont(f);
            p.setPen(Qt::black);
            p.drawText(QRect(0, quiet / 2 + barHeight, w, digitsH + quiet / 3), Qt::AlignHCenter | Qt::AlignVCenter, code);
        }
        return img;
    }

    bool savePng(const QString &code, const QString &path, QString *error)
    {
        const QImage img = render(code);
        if (img.isNull())
        {
            if (error) *error = "Barcode must be 6 digits and cannot start with 0.";
            return false;
        }
        QDir().mkpath(QFileInfo(path).absolutePath());
        if (!img.save(path, "PNG"))
        {
            if (error) *error = "Could not write " + path;
            return false;
        }
        return true;
    }
}
