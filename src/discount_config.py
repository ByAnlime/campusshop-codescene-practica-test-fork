"""Reglas de descuentos, envio e impuestos de CampusShop."""

CATEGORY_BULK_DISCOUNTS = {
    "books": {"min_qty": 3, "rate": 0.10},
    "electronics": {"min_qty": 2, "rate": 0.05},
    "apparel": {"min_qty": 4, "rate": 0.12},
}

LOYALTY_DISCOUNTS = {
    "regular": 0.0,
    "student": 0.08,
    "vip": 0.15,
}

COUPON_RULES = {
    "WELCOME10": {"type": "percent", "value": 0.10, "min_subtotal": 40.0},
    "BLACKFRIDAY": {"type": "percent", "value": 0.20, "min_subtotal": 80.0},
    "FREESHIP": {"type": "free_shipping", "value": 0.0, "min_subtotal": 30.0},
    "CAMPUS5": {"type": "flat", "value": 5.0, "min_subtotal": 25.0},
}

COUNTRY_TAX_RATES = {
    "ES": 0.21,
    "FR": 0.20,
    "DE": 0.19,
    "UK": 0.20,
    "US": 0.08,
}

EU_COUNTRIES = {"ES", "FR", "DE"}
FREE_SHIPPING_THRESHOLD = 100.0
GIFT_WRAP_FEE_PER_ITEM = 2.50
FRAGILE_HANDLING_FEE = 4.00
EXPRESS_SURCHARGE = 9.99


def get_tax_rate(country: str) -> float:
    return COUNTRY_TAX_RATES.get(country.upper(), 0.15)


def get_coupon_rule(code: str | None) -> dict | None:
    if not code:
        return None
    return COUPON_RULES.get(code.upper())

# Config revision 13
