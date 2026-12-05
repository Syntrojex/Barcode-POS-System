#pragma once

/**
 * @file RecordOrderPage.h
 * @brief Primary interactive POS cashier screen for recording orders and completing checkout.
 * @author Ali Abdullah (25L-3022)
 *
 * Implements the core Point of Sale GUI workflow for Increment 2:
 * - Barcode entry, product preview, cart and a fixed checkout summary.
 * - Keyboard shortcuts: F2 (Hold), F4 (Product Description), F9 (Camera), F10 (Checkout).
 * - Real-time stock validation and dynamic bill subtotal calculation.
 * - Integration with Dialogs::payment() and Dialogs::receipt().
 */

#include "AppState.h"
#include "UserRole.h"
#include <QMap>
#include <QPair>
#include <QVector>
#include <QWidget>
#include <optional>

class QFrame;
class QHBoxLayout;
class QLabel;
class ElidedLabel;
class QLineEdit;
class QPushButton;
class QTableWidget;
class CameraFeedWidget;

/**
 * @class RecordOrderPage
 * @brief Main cashier interface managing active order drafts, shopping cart items, and billing settlement.
 */
class RecordOrderPage : public QWidget
{
    Q_OBJECT
public:
    /**
     * @brief Constructs the RecordOrderPage and builds its user interface components.
     * @param parent Optional parent widget.
     */
    explicit RecordOrderPage(QWidget* parent = nullptr);

public slots:
    /** @brief Shifts keyboard focus to the barcode input field. */
    void focusInput();

    /** @brief Starts the camera scanner. */
    void simulateScan();

    /** @brief Opens the catalog picker. */
    void quickLookup();

    /** @brief Triggers order checkout and launches the payment settlement dialog (F10 shortcut). */
    void checkout();

    /**
     * @brief Processes a scanned or typed barcode string, looking up matching inventory.
     * @param code Decoded barcode string.
     * @param fromScanner True if emitted from camera scanner; false if typed manually.
     */
    void showCode(const QString& code, bool fromScanner);

    /**
     * @brief Adds a batch of checked barcode-scanned items (barcode, quantity) directly to the cart
     *        so the cashier can generate a collective bill.
     */
    QVector<QPair<QString, int>> addScannedBatch(const QVector<QPair<QString, int>>& items);

    /** @brief Discards the current cart and resets the interface for a new customer transaction. */
    void newDraft();

    /** @brief Opens the Product Description for the product on screen (F4). */
    void describeCurrent();

    /** @brief Puts the current order on hold (parked in UiStore) and starts a fresh one (F2). One press, no dialog. */
    void holdOrder();

    /** @brief Resumes a parked (on-hold) order by its code, e.g. "HLD-108" (click on the parked strip). */
    void resumeParked(const QString& code);

    /**
     * @brief Opens an existing order in this screen for editing. Called after the manager approved the edit of a paid
     *        order (Orders page) or when resuming an in-progress order. The screen shows an "Editing order" banner.
     */
    void loadOrderForEdit(const QString& orderId);

    /** @brief Role of the signed-in user (Manager may also approve edits on the spot). */
    void setRole(UserRole role);

signals:
    /** @brief Emits a transient user notification toast message on the main window. */
    void toast(const QString& message);

    /** @brief A bill was just created for this order: the shell opens it on the Bills page ("New Order [Space]" there). */
    void billReady(const QString& orderId);

private:
    /**
     * @struct CartLine
     * @brief In-memory shopping cart item tracking product metadata and selected quantity.
     */
    struct CartLine
    {
        ProductInfo p;  ///< Cached snapshot of product details.
        int qty = 1;    ///< Quantity added to cart.
    };

    QWidget* buildBarcodeStrip();
    QWidget* buildCustomerStrip();
    QWidget* buildEditBanner();  ///< amber "Editing order #..." bar (hidden unless an order is being edited)
    void setEditMode(const QString& orderId, const QString& text); ///< empty id = leave edit mode
    QWidget* buildParkedStrip(); ///< "Parked (n)" chips of the orders on hold
    QWidget* buildProductPane();
    QWidget* buildCart();
    QWidget* buildSummary();
    void setCameraActive(bool active);
    void setPreview(const std::optional<ProductInfo>& p);
    void processBarcode(const QString& codeIn, bool fromScanner, bool playAudio);
    bool addToCart(const ProductInfo& p, int qty = 1);
    void changeQty(int row, int delta);
    void removeRow(int row);
    void rebuildTable();
    void updateTotals();
    void loadDemoDraft();
    void rebuildParked();        ///< redraws the on-hold chips (also keeps the "4m ago" texts fresh)
    QVector<ReceiptLine> cartLines() const;
    // Empty when `add` more units of product `id` fit (the cart already has `have`); otherwise the reason.
    // While a paid order is edited, the units that order already took from stock count as available.
    QString stockIssue(int id, int have, int add) const;
    void startFresh(const QString& message = QString()); ///< empty cart, new order number, ready to scan

    UserRole m_role = UserRole::Cashier;
    QVector<CartLine> m_cart;
    std::optional<ProductInfo> m_preview;
    int m_nextCustomLine = 1;

    QLineEdit* m_customer;
    QLineEdit* m_contact;
    QLineEdit* m_manual;
    QLabel* m_sessionId;

    CameraFeedWidget* m_feed;
    QWidget* m_cameraPanel;
    QPushButton* m_camToggle;
    QPushButton* m_addBtn;
    QPushButton* m_descBtn;
    ElidedLabel* m_pName;
    QLabel* m_pPrice;
    QLabel* m_pMeta;
    QLabel* m_pStock;
    QLabel* m_pBadge;

    QTableWidget* m_table;
    QLabel* m_itemsBadge;
    QLabel* m_gross;
    QLabel* m_disc;
    QLabel* m_tax;
    QLabel* m_total;
    QPushButton* m_checkout;
    QPushButton* m_hold;
    QLabel* m_parkTitle;
    QLabel* m_parkEmpty;
    QWidget* m_parkedList;
    QHBoxLayout* m_parkChips;
    QFrame* m_editBanner = nullptr;
    QLabel* m_editText = nullptr;
    QString m_editingId; ///< paid order being edited (empty = a normal new order)
    QString m_heldId;    ///< on-hold order resumed into the cart (paid / held again under the same Order ID)
    QMap<int, int> m_stockCredit; ///< productId -> units the edited paid order already took from stock
};
