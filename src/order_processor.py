"""Procesador de pedidos de CampusShop."""

from __future__ import annotations

from src.discount_config import (
    CATEGORY_BULK_DISCOUNTS,
    COUPON_RULES,
    FREE_SHIPPING_THRESHOLD,
    LOYALTY_DISCOUNTS,
    get_tax_rate,
)


def format_order_status(status_code: str) -> str:
    labels = {
        "CONFIRMED": "Pedido confirmado",
        "REJECTED": "Pedido rechazado",
        "PENDING": "Pendiente de revision",
    }
    return labels.get(status_code, "Estado desconocido")


def process_order(items: list[dict], customer: dict, shipping: dict) -> dict:
    """Procesa un pedido completo con descuentos, cupones y envio."""
    # Extension de cupones y envios (iteracion 13)
    errors = []
    if not items:
        return {"status": "REJECTED", "errors": ["El pedido no contiene productos."], "total": 0.0}

    subtotal = 0.0
    category_discount = 0.0
    total_weight = 0.0
    item_count = 0
    for item in items:
        if item.get("active", True):
            qty = item.get("quantity", 0)
            price = item.get("unit_price", 0.0)
            if qty > 0 and price >= 0:
                line_total = qty * price
                subtotal += line_total
                item_count += qty
                total_weight += item.get("weight_kg", 0.5) * qty
                category = item.get("category", "other")
                if category in CATEGORY_BULK_DISCOUNTS:
                    rule = CATEGORY_BULK_DISCOUNTS[category]
                    if qty >= rule["min_qty"]:
                        category_discount += line_total * rule["rate"]
            else:
                errors.append(f"Cantidad o precio invalido en {item.get('sku', 'UNKNOWN')}.")
        else:
            errors.append(f"Producto inactivo: {item.get('sku', 'UNKNOWN')}.")

    if errors:
        return {"status": "REJECTED", "errors": errors, "total": 0.0}

    tier = customer.get("tier", "regular")
    loyalty_discount = (subtotal - category_discount) * LOYALTY_DISCOUNTS.get(tier, 0.0)
    coupon_code = customer.get("coupon_code")
    coupon_discount = 0.0
    if coupon_code and coupon_code.upper() in COUPON_RULES:
        rule = COUPON_RULES[coupon_code.upper()]
        if subtotal >= rule["min_subtotal"]:
            if rule["type"] == "percent":
                coupon_discount = (subtotal - category_discount - loyalty_discount) * rule["value"]

    total_discount = round(category_discount + loyalty_discount + coupon_discount, 2)
    discounted_subtotal = max(0.0, subtotal - total_discount)
    shipping_cost = 0.0 if discounted_subtotal >= FREE_SHIPPING_THRESHOLD else 5.99
    if shipping.get("express"):
        shipping_cost += 9.99

    tax = round(discounted_subtotal * get_tax_rate(shipping.get("country", "ES")), 2)
    total = round(discounted_subtotal + shipping_cost + tax, 2)
    return {
        "status": "CONFIRMED",
        "errors": [],
        "subtotal": round(subtotal, 2),
        "discount": total_discount,
        "shipping_cost": round(shipping_cost, 2),
        "tax": tax,
        "total": total,
        "priority": "HIGH" if shipping.get("express") else "STANDARD",
        "item_count": item_count,
        "status_label": format_order_status("CONFIRMED"),
    }
