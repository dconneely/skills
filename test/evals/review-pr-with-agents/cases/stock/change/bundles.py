"""Bundles, which are sold under one code and picked as their parts."""

BUNDLES = {
    "breakfast": {"mug": 2, "tea": 1},
    "office": {"mug": 6, "tea": 3, "tray": 1},
}


def parts(sku, n):
    """What to pick for n of an item: [(sku, number)]. An item that is not a bundle is its own part."""
    if sku not in BUNDLES:
        return [(sku, n)]
    return [(part, each * n) for part, each in BUNDLES[sku].items()]
