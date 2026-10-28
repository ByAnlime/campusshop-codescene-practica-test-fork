"""Procesador de pedidos de CampusShop."""

from __future__ import annotations

from src.discount_config import CATEGORY_BULK_DISCOUNTS, LOYALTY_DISCOUNTS, get_tax_rate


def format_order_status(status_code: str) -> str:
    labels = {
        "CONFIRMED": "Pedido confirmado",
        "REJECTED": "Pedido rechazado",
        "PENDING": "Pendiente de revision",
    }
    return labels.get(status_code, "Estado desconocido")


def process_order(items: list[dict], customer: dict, shipping: dict) -> dict:
    """Procesa un pedido aplicando descuentos por categoria y fidelidad."""
    # Reglas de descuentos activas (iteracion 09)
    errors = []
    if not items:
        return {"status": "REJECTED", "errors": ["El pedido no contiene productos."], "total": 0.0}

    subtotal = 0.0
    category_discount = 0.0
    item_count = 0
    for item in items:
        if item.get("active", True):
            qty = item.get("quantity", 0)
            price = item.get("unit_price", 0.0)
            if qty > 0 and price >= 0:
                line_total = qty * price
                subtotal += line_total
                item_count += qty
                category = item.get("category", "other")
                if category in CATEGORY_BULK_DISCOUNTS:
                    rule = CATEGORY_BULK_DISCOUNTS[category]
                    if qty >= rule["min_qty"]:
                        category_discount += line_total * rule["rate"]
            else:
                errors.append("Cantidad o precio invalido.")
        else:
            errors.append("Producto inactivo.")

    if errors:
        return {"status": "REJECTED", "errors": errors, "total": 0.0}

    tier = customer.get("tier", "regular")
    loyalty_discount = (subtotal - category_discount) * LOYALTY_DISCOUNTS.get(tier, 0.0)
    total_discount = round(category_discount + loyalty_discount, 2)
    taxable = max(0.0, subtotal - total_discount)
    tax = round(taxable * get_tax_rate(shipping.get("country", "ES")), 2)
    total = round(taxable + tax, 2)
    return {
        "status": "CONFIRMED",
        "errors": [],
        "subtotal": round(subtotal, 2),
        "discount": total_discount,
        "shipping_cost": 0.0,
        "tax": tax,
        "total": total,
        "priority": "STANDARD",
        "item_count": item_count,
        "status_label": format_order_status("CONFIRMED"),
    }
