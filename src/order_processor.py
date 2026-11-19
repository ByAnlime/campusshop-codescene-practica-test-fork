"""Procesador de pedidos y presupuestos de CampusShop."""

from __future__ import annotations

from src.discount_config import (
    CATEGORY_BULK_DISCOUNTS,
    COUPON_RULES,
    EU_COUNTRIES,
    EXPRESS_SURCHARGE,
    FRAGILE_HANDLING_FEE,
    FREE_SHIPPING_THRESHOLD,
    GIFT_WRAP_FEE_PER_ITEM,
    LOYALTY_DISCOUNTS,
    get_tax_rate,
)


def format_order_status(status_code: str) -> str:
    """Devuelve una etiqueta legible para el estado del pedido."""
    labels = {
        "CONFIRMED": "Pedido confirmado",
        "REJECTED": "Pedido rechazado",
        "PENDING": "Pendiente de revision",
    }
    return labels.get(status_code, "Estado desconocido")


def _calculate_shipping_and_tax(
    subtotal,
    total_weight,
    item_count,
    country,
    express,
    customer_tier,
    coupon_code,
    is_gift,
):
    """Calcula gastos de envio, recargos e impuestos a partir de multiples parametros."""
    country_code = (country or "ES").upper()
    free_shipping = False

    if (
        (subtotal >= FREE_SHIPPING_THRESHOLD and country_code in EU_COUNTRIES)
        or (customer_tier == "vip" and subtotal >= 50.0 and not express)
        or (coupon_code and coupon_code.upper() == "FREESHIP" and subtotal >= 30.0)
    ):
        free_shipping = True

    if free_shipping:
        shipping_cost = 0.0
    else:
        if country_code == "ES":
            if total_weight <= 2.0:
                shipping_cost = 4.99
            elif total_weight <= 5.0:
                shipping_cost = 7.99
            else:
                shipping_cost = 12.99
        elif country_code in EU_COUNTRIES:
            if total_weight <= 2.0:
                shipping_cost = 9.99
            elif total_weight <= 5.0:
                shipping_cost = 14.99
            else:
                shipping_cost = 22.99
        else:
            if total_weight <= 2.0:
                shipping_cost = 18.99
            elif total_weight <= 5.0:
                shipping_cost = 28.99
            else:
                shipping_cost = 39.99

    if express:
        if country_code == "ES":
            shipping_cost += EXPRESS_SURCHARGE
        elif country_code in EU_COUNTRIES:
            shipping_cost += EXPRESS_SURCHARGE + 5.0
        else:
            shipping_cost += EXPRESS_SURCHARGE + 15.0

    if is_gift and item_count > 0:
        shipping_cost += item_count * GIFT_WRAP_FEE_PER_ITEM

    tax_rate = get_tax_rate(country_code)
    tax = round(subtotal * tax_rate, 2)
    return round(shipping_cost, 2), tax


def process_order(items: list[dict], customer: dict, shipping: dict) -> dict:
    """Procesa un pedido completo: validacion, descuentos, envio, impuestos y prioridad."""
    errors = []
    if not items:
        return {
            "status": "REJECTED",
            "errors": ["El pedido no contiene productos."],
            "subtotal": 0.0,
            "discount": 0.0,
            "shipping_cost": 0.0,
            "tax": 0.0,
            "total": 0.0,
            "priority": "LOW",
            "item_count": 0,
            "status_label": format_order_status("REJECTED"),
        }

    if not customer or not customer.get("id"):
        return {
            "status": "REJECTED",
            "errors": ["Falta identificador de cliente."],
            "subtotal": 0.0,
            "discount": 0.0,
            "shipping_cost": 0.0,
            "tax": 0.0,
            "total": 0.0,
            "priority": "LOW",
            "item_count": 0,
            "status_label": format_order_status("REJECTED"),
        }

    # Bloque 1 (rev 15): Validacion de lineas, calculo de subtotal y descuentos por categoria
    subtotal = 0.0
    category_discount = 0.0
    total_weight = 0.0
    item_count = 0
    has_fragile = False
    has_electronics = False

    for item in items:
        if item is not None:
            if item.get("active", True):
                qty = item.get("quantity", 0)
                price = item.get("unit_price", -1.0)
                if qty > 0 and price >= 0:
                    stock = item.get("stock")
                    if stock is not None and qty > stock:
                        errors.append(f"Stock insuficiente para {item.get('sku', 'UNKNOWN')}.")
                    else:
                        line_total = qty * price
                        subtotal += line_total
                        item_count += qty
                        total_weight += item.get("weight_kg", 0.5) * qty
                        if item.get("fragile"):
                            has_fragile = True
                        category = item.get("category", "other")
                        if category == "electronics":
                            has_electronics = True
                        if category in CATEGORY_BULK_DISCOUNTS:
                            rule = CATEGORY_BULK_DISCOUNTS[category]
                            if qty >= rule["min_qty"]:
                                if category == "books" and qty >= 10:
                                    category_discount += line_total * (rule["rate"] + 0.05)
                                else:
                                    category_discount += line_total * rule["rate"]
                else:
                    errors.append(f"Cantidad o precio invalido en {item.get('sku', 'UNKNOWN')}.")
            else:
                errors.append(f"Producto inactivo: {item.get('sku', 'UNKNOWN')}.")
        else:
            errors.append("Linea de pedido vacia.")

    if errors:
        return {
            "status": "REJECTED",
            "errors": errors,
            "subtotal": 0.0,
            "discount": 0.0,
            "shipping_cost": 0.0,
            "tax": 0.0,
            "total": 0.0,
            "priority": "LOW",
            "item_count": 0,
            "status_label": format_order_status("REJECTED"),
        }

    # Bloque 2: Fidelidad del cliente y cupones promocionales
    tier = customer.get("tier", "regular")
    after_category = subtotal - category_discount
    loyalty_discount = 0.0

    if tier in LOYALTY_DISCOUNTS:
        if tier == "vip":
            if subtotal >= 200.0 or (customer.get("years_active", 0) >= 3 and item_count >= 3):
                loyalty_discount = after_category * (LOYALTY_DISCOUNTS["vip"] + 0.03)
            else:
                loyalty_discount = after_category * LOYALTY_DISCOUNTS["vip"]
        elif tier == "student":
            if customer.get("verified_student", False):
                if has_electronics and subtotal >= 150.0:
                    loyalty_discount = after_category * (LOYALTY_DISCOUNTS["student"] + 0.02)
                else:
                    loyalty_discount = after_category * LOYALTY_DISCOUNTS["student"]
            else:
                loyalty_discount = 0.0
        else:
            loyalty_discount = 0.0

    coupon_code = customer.get("coupon_code")
    coupon_discount = 0.0
    after_loyalty = after_category - loyalty_discount
    if coupon_code:
        normalized_code = coupon_code.upper()
        if normalized_code in COUPON_RULES:
            coupon = COUPON_RULES[normalized_code]
            if subtotal >= coupon["min_subtotal"]:
                if coupon["type"] == "percent":
                    if not (tier == "vip" and normalized_code == "BLACKFRIDAY"):
                        coupon_discount = after_loyalty * coupon["value"]
                    else:
                        coupon_discount = after_loyalty * 0.10
                elif coupon["type"] == "flat":
                    coupon_discount = min(after_loyalty, coupon["value"])

    total_discount = round(category_discount + loyalty_discount + coupon_discount, 2)
    discounted_subtotal = round(max(0.0, subtotal - total_discount), 2)

    # Bloque 3: Envio, recargos de fragilidad, impuestos y prioridad logistica
    country = shipping.get("country", "ES") if shipping else "ES"
    express = bool(shipping.get("express", False)) if shipping else False
    is_gift = bool(shipping.get("is_gift", False)) if shipping else False

    shipping_cost, tax = _calculate_shipping_and_tax(
        discounted_subtotal,
        total_weight,
        item_count,
        country,
        express,
        tier,
        coupon_code,
        is_gift,
    )

    if has_fragile:
        shipping_cost = round(shipping_cost + FRAGILE_HANDLING_FEE, 2)

    if (express and tier == "vip") or (express and discounted_subtotal >= 250.0):
        priority = "URGENT"
    elif express or (tier == "vip" and discounted_subtotal >= 100.0):
        priority = "HIGH"
    elif discounted_subtotal >= 50.0 or item_count >= 5:
        priority = "STANDARD"
    else:
        priority = "LOW"

    total = round(discounted_subtotal + shipping_cost + tax, 2)
    return {
        "status": "CONFIRMED",
        "errors": [],
        "subtotal": round(subtotal, 2),
        "discount": total_discount,
        "shipping_cost": shipping_cost,
        "tax": tax,
        "total": total,
        "priority": priority,
        "item_count": item_count,
        "status_label": format_order_status("CONFIRMED"),
    }


def calculate_quote_preview(items: list[dict], customer: dict, shipping: dict) -> dict:
    """Calcula una estimacion rapida del pedido antes de confirmar (codigo duplicado)."""
    subtotal = 0.0
    category_discount = 0.0
    item_count = 0
    has_electronics = False

    if items:
        for item in items:
            if item is not None:
                if item.get("active", True):
                    qty = item.get("quantity", 0)
                    price = item.get("unit_price", -1.0)
                    if qty > 0 and price >= 0:
                        line_total = qty * price
                        subtotal += line_total
                        item_count += qty
                        category = item.get("category", "other")
                        if category == "electronics":
                            has_electronics = True
                        if category in CATEGORY_BULK_DISCOUNTS:
                            rule = CATEGORY_BULK_DISCOUNTS[category]
                            if qty >= rule["min_qty"]:
                                if category == "books" and qty >= 10:
                                    category_discount += line_total * (rule["rate"] + 0.05)
                                else:
                                    category_discount += line_total * rule["rate"]

    tier = customer.get("tier", "regular") if customer else "regular"
    after_category = subtotal - category_discount
    loyalty_discount = 0.0
    if tier in LOYALTY_DISCOUNTS:
        if tier == "vip":
            if subtotal >= 200.0 or (customer.get("years_active", 0) >= 3 and item_count >= 3):
                loyalty_discount = after_category * (LOYALTY_DISCOUNTS["vip"] + 0.03)
            else:
                loyalty_discount = after_category * LOYALTY_DISCOUNTS["vip"]
        elif tier == "student":
            if customer.get("verified_student", False):
                if has_electronics and subtotal >= 150.0:
                    loyalty_discount = after_category * (LOYALTY_DISCOUNTS["student"] + 0.02)
                else:
                    loyalty_discount = after_category * LOYALTY_DISCOUNTS["student"]

    total_discount = round(category_discount + loyalty_discount, 2)
    estimated_total = round(max(0.0, subtotal - total_discount), 2)
    country = (shipping.get("country", "ES") if shipping else "ES").upper()
    eligible_free_shipping = (
        estimated_total >= FREE_SHIPPING_THRESHOLD and country in EU_COUNTRIES
    )

    return {
        "estimated_subtotal": round(subtotal, 2),
        "estimated_discount": total_discount,
        "estimated_total_before_shipping": estimated_total,
        "eligible_for_free_shipping": eligible_free_shipping,
    }
