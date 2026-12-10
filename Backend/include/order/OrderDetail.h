#pragma once

#include <string>

namespace barcodehub::order {

// An OrderDetail.txt row retains the order ID, catalog product ID, barcode, and quantity.
// Billing looks up current prices by product ID when it builds a preview.
struct OrderDetail {
    std::string orderId;
    std::string productId;
    std::string productBarcode;
    double quantity{0.0};
    bool isValid(std::string* error = nullptr) const;
};

} // namespace barcodehub::order
