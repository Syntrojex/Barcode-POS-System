#include "MainWindow.h"
#include "Theme.h"
#include <QApplication>
#include <QFont>
#include <QIcon>
#include "Dialogs.h"
#include <QStyleFactory>

int main(int argc, char *argv[])
{
    QApplication app(argc, argv);
    QApplication::setApplicationName("BarcodeHub");
    QApplication::setWindowIcon(QIcon(":/app/pos_icon.png"));
    QApplication::setStyle(QStyleFactory::create("Fusion")); // identical look on every platform
    QFont f = app.font();
    f.setPointSizeF(9.5);
    app.setFont(f);
    app.setStyleSheet(Theme::styleSheet());

    while (true)
    {
        UserRole role = UserRole::Cashier;
        QString name;
        if (!Dialogs::login(nullptr, role, name))
            return 0; // sign-in window closed
        MainWindow w(role, name);
        w.show();
        app.exec();
        if (!w.loggedOut())
            return 0;
    }
}