# Changelog

All notable changes to **BarcodeHub** are documented in this file.

## [3.0.0] — Increment 3: Inventory, Discounts, Reporting & Advanced Billing

### Added

- Added product category management through the GUI, stored in `PCategory.txt`.
- Implemented category-based barcode generation using the first two digits of the barcode.
- Added category IDs to product records in `Product.txt`.
- Enabled managers to generate barcodes and add or edit products.
- Added inventory viewing and inventory updates for managers.
- Implemented automatic stock updates with every order.
- Added PDF bill printing for cashiers and managers.
- Introduced `BillDetail.txt` to store individual product lines for each bill.
- Introduced `Seasons.txt` for seasonal discount management.
- Enabled managers to add seasonal discounts and activate or deactivate them.
- Implemented automatic seasonal discounts based on active seasons and bill dates.
- Added special discounts with a maximum limit of 8%.
- Added management reports for incomplete orders, completed orders, cash sales, all sales, top ten most sold items, and top ten items by remaining stock.
- Introduced separate cashier and manager features through the user interface.

### Changed

- Existing orders can now be opened and edited.
- Paid orders can be edited within 7 days of payment after manager approval.
- Editing a paid order updates the existing order while retaining its Order ID and Bill ID.
- Payment date and time are preserved during order edits, ensuring the editing window does not restart.
- `OrderDetail.txt`, `Bill.txt`, and `BillDetail.txt` are updated when an existing order is edited.
- Stock adjustments during edits are calculated using quantity differences rather than treating the edited order as a new sale.
- Previously purchased quantities are considered available when editing a paid order.
- On-hold orders are saved in `Order.txt` with an `on-hold` status and can be resumed directly from the Orders page.
- On-hold orders persist after application restarts and can be completed under the same Order ID.
- Reduced interactions required for recording orders, placing orders on hold, and resuming orders.
- Extended `Bill.txt` to store amount received, balance returned, seasonal discount, special discount, bill date, and bill time.
- Updated the Discounts page to reflect the seasonal discount requirements, including date-based configuration and active/inactive status.
- Prevented overlapping active seasons to ensure a bill date matches at most one active seasonal discount.
- Removed the unused per-category seasonal discount filter.
- Improved the Discounts page layout, form scrolling, and table column visibility.
- Manager edit approvals are now handled through an approval request workflow instead of entering a manager PIN on the cashier screen.
- Managers can approve or reject edit requests from the Orders page.
- Edit approval requests are stored in `data/EditRequests.txt` and persist across application restarts.
- An approved edit request is consumed after the edit is saved or cancelled.
- Managers can edit paid orders directly without submitting a separate approval request.

### Fixed

- Fixed paid order editing so that changes apply to the original order instead of creating a new order and archiving the original.
- Fixed stock handling when editing orders with low-stock products.
- Removed hard-coded demonstration on-hold orders.
- Removed the duplicate `Frontend/src/ui/RecordOrderPage .cpp` file that was being compiled alongside `RecordOrderPage.cpp`.
- Added backup and rollback handling for record files during payment and order editing operations to restore data if a transaction fails.
- Fixed the seasonal discount status display for inactive seasons.
- Removed the demo manager ID/PIN validation from the order editing workflow.

### Changed — barcodes are 6-digit Code 128

- A product barcode is now 6 digits: Category Id (2 digits) + item serial (4 digits), e.g. `110102`. The first
  digit can never be 0, so Category Ids are 10-99. Up to 9999 products per category.
- Barcodes are drawn and read as Code 128, character set C (Start C, three digit pairs, checksum, Stop), with the
  project's own code - no barcode library. `Backend/…/product/Code128.h/.cpp` holds the symbol table and checksum;
  `BarcodeArt` draws it and the scanner `Decoder` reads it (also upside down and sideways).
- Existing data converted: category `01 General Store` is now `11`, and each product kept its item number
  (`01001020` → `110102`). Barcode images in `data/barcodes/` were regenerated.

### Development Notes

- Increment 3 extends the Point of Sale system introduced in Increment 2.
- Project requirements and design documentation are maintained in `Project-Planning/Increment-3.md`.
- Increment 3 completes the Inventory, Discounts, Reporting, and Advanced Billing requirements.

## [2.0.0] — Increment 2: Point of Sale System

### Added

- Introduced a GUI-based Point of Sale workflow.
- Implemented product management using `Product.txt`.
- Added product lookup by barcode and product ID.
- Displayed product specifications and validated available stock.
- Integrated camera-based barcode scanning with the POS.
- Implemented cart and order management.
- Generated unique 8-digit Order IDs.
- Stored order records in `Order.txt`.
- Stored product details and quantities in `OrderDetail.txt`.
- Implemented bill generation and payment calculations.
- Saved generated bills in `Bill.txt`.
- Added support for cash, card, and wallet payment modes.

### Development Notes

- Increment 2 extends the barcode generator and reader introduced in Increment 1.
- The system uses modular components to promote separation of responsibilities, reusability, and maintainability.
- Increment 2 completed the core POS workflow.

## [1.0.0] — Increment 1: Initial Project Setup

### Added

- Established the initial project structure and directory organization.
- Configured CMake as the project build system.
- Implemented the Qt Widgets-based desktop application foundation.
- Created the initial application window and navigation.
- Implemented barcode generation for six-digit numeric input.
- Implemented barcode reading functionality.
- Added the Decode Barcode interface with camera and image-upload sections.
- Introduced the initial Scan Logs interface.
- Organized backend modules for barcode generation, reading, and scanning.
- Added project documentation and contribution guidelines.

### Notes

- Established the foundational barcode generation and reading functionality.
- Increment 1 serves as the base for the POS capabilities introduced in Increment 2.
