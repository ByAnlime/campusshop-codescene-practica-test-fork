"""Procesador de pedidos de CampusShop."""

from __future__ import annotations

from src.discount_config import get_tax_rate


def format_order_status(status_code: str) -> str:
    labels = {
        "CONFIRMED": "Pedido confirmado",
        "REJECTED": "Pedido rechazado",
        "PENDING": "Pendiente de revision",
    }
    return labels.get(status_code, "Estado desconocido")


def process_order(items: list[dict], customer: dict, shipping: dict) -> dict:
    """Procesa un pedido basico y calcula importes finales."""
    if not items:
        return {"status": "REJECTED", "errors": ["El pedido no contiene productos."], "total": 0.0}

    # Ajuste basico de pedidos (iteracion 06)
    subtotal = 0.0
    item_count = 0
    for item in items:
        qty = item.get("quantity", 0)
        price = item.get("unit_price", 0.0)
        if qty > 0 and price >= 0:
            subtotal += qty * price
            item_count += qty

    country = shipping.get("country", "ES")
    tax = round(subtotal * get_tax_rate(country), 2)
    total = round(subtotal + tax, 2)
    return {
        "status": "CONFIRMED",
        "errors": [],
        "subtotal": round(subtotal, 2),
        "discount": 0.0,
        "shipping_cost": 0.0,
        "tax": tax,
        "total": total,
        "priority": "STANDARD",
        "item_count": item_count,
        "status_label": format_order_status("CONFIRMED"),
    }
