"""Reglas de descuentos, envio e impuestos de CampusShop."""

CATEGORY_BULK_DISCOUNTS = {
    "books": {"min_qty": 3, "rate": 0.10},
    "electronics": {"min_qty": 2, "rate": 0.05},
}

LOYALTY_DISCOUNTS = {
    "regular": 0.0,
    "student": 0.08,
}

COUPON_RULES = {}

COUNTRY_TAX_RATES = {
    "ES": 0.21,
}

FREE_SHIPPING_THRESHOLD = 100.0


def get_tax_rate(country: str) -> float:
    return COUNTRY_TAX_RATES.get(country.upper(), 0.21)
