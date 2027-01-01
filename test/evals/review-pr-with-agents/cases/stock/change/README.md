# stock

Stock and orders of a small mail-order shop.

- `stock.py` holds what is on the shelves and what is reserved for orders.
- `bundles.py` lists the parts of each bundle. A bundle has no stock of its own.
- `orders.py` takes an order and reserves its stock, `payments.py` records what is paid for it, and
  `shipping.py` sends it, in one parcel or several.
- `lapse.py` runs every night. An order that still owes money after 3 days lapses.
- `desk.py` cancels an order, and `buying.py` lists what to buy.
