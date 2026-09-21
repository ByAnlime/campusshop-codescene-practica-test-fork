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
}

COUNTRY_TAX_RATES = {
    "ES": 0.21,
    "FR": 0.20,
}

FREE_SHIPPING_THRESHOLD = 100.0


def get_tax_rate(country: str) -> float:
    return COUNTRY_TAX_RATES.get(country.upper(), 0.21)
